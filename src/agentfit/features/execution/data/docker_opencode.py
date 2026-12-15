"""Docker-isolated OpenCode runner (executes OpenCode inside a restricted container)."""

import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

from agentfit.features.execution.data.egress_proxy import EgressProxyServer
from agentfit.features.execution.data.opencode_parser import parse_opencode_jsonl
from agentfit.features.execution.domain.models import AgentInvocationResult, BudgetLimits
from agentfit.features.execution.domain.network_policy import (
    NETWORK_MODE_MODEL_API_ONLY,
    NetworkEvent,
    NetworkPolicy,
)
from agentfit.features.execution.domain.ports import SandboxUnavailableError

DOCKER_BINARY = "docker"
DEFAULT_IMAGE_NAME = "agentfit-opencode-python:2.4.1"
DEFAULT_AUTH_VOLUME = "agentfit-opencode-auth"
DOCKER_PROBE_TIMEOUT_SECONDS = 15
DOCKER_BUILD_TIMEOUT_SECONDS = 600
DOCKER_KILL_TIMEOUT_SECONDS = 15

CONTAINER_WORKDIR = "/workspace"
CONTAINER_HOME = "/var/lib/agent"
CONTAINER_CPUS = "2"
CONTAINER_MEMORY = "4g"
CONTAINER_PIDS_LIMIT = "256"
STATE_TMP_PREFIX = "agentfit-oc-state-"
HOST_GATEWAY_ALIAS = "host.docker.internal"
PROXY_BIND_ALL = "0.0.0.0"


def _default_dockerfile_dir() -> Path:
    # Project root is four parents above `.../features/execution/data/docker_opencode.py`.
    return Path(__file__).resolve().parents[5] / "docker" / "opencode-python"


AUTH_FILE_NAME = "auth.json"
CONFIG_FILE_NAMES: tuple[str, ...] = ("cli.json", "opencode.jsonc", "service.json")


def _copy_selected_files(src_dir: Path, dst_dir: Path, names: tuple[str, ...]) -> Path | None:
    if not src_dir.is_dir():
        return None
    copied = False
    for name in names:
        candidate = src_dir / name
        if candidate.is_file():
            dst_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(candidate, dst_dir / name)
            copied = True
    return dst_dir if copied else None


def _build_docker_command(
    container_name: str,
    image: str,
    workdir: Path,
    model: str,
    config_copy: Path | None,
    share_copy: Path | None,
    auth_volume: str | None = None,
    proxy_port: int | None = None,
) -> list[str]:
    cmd = [
        DOCKER_BINARY,
        "run",
        "--rm",
        "-i",
        "--name",
        container_name,
        "--cpus",
        CONTAINER_CPUS,
        "--memory",
        CONTAINER_MEMORY,
        "--pids-limit",
        CONTAINER_PIDS_LIMIT,
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "-w",
        CONTAINER_WORKDIR,
        "-v",
        f"{workdir.resolve()}:{CONTAINER_WORKDIR}",
    ]
    if config_copy is not None:
        cmd.extend(["-v", f"{config_copy.resolve()}:{CONTAINER_HOME}/.config/opencode:ro"])
    if auth_volume is not None:
        cmd.extend(["-v", f"{auth_volume}:{CONTAINER_HOME}/.local/share/opencode"])
    elif share_copy is not None:
        cmd.extend(["-v", f"{share_copy.resolve()}:{CONTAINER_HOME}/.local/share/opencode"])
    if proxy_port is not None:
        proxy_url = f"http://{HOST_GATEWAY_ALIAS}:{proxy_port}"
        cmd.extend(
            [
                "--add-host",
                f"{HOST_GATEWAY_ALIAS}:host-gateway",
                "-e",
                f"HTTP_PROXY={proxy_url}",
                "-e",
                f"HTTPS_PROXY={proxy_url}",
                "-e",
                f"http_proxy={proxy_url}",
                "-e",
                f"https_proxy={proxy_url}",
                "-e",
                "NO_PROXY=localhost,127.0.0.1",
            ]
        )
    cmd.extend(
        [
            image,
            "opencode",
            "run",
            "-m",
            model,
            "--format",
            "json",
            "--auto",
        ]
    )
    return cmd


class DockerOpenCodeRunner:
    """Runs OpenCode inside a Docker container with CPU/RAM/PID limits and timeout."""

    def __init__(
        self,
        image: str = DEFAULT_IMAGE_NAME,
        dockerfile_dir: Path | None = None,
        host_home: Path | None = None,
        auth_volume: str = DEFAULT_AUTH_VOLUME,
        network_mode: str = NETWORK_MODE_MODEL_API_ONLY,
        network_policy: NetworkPolicy | None = None,
    ) -> None:
        self._image = image
        self._dockerfile_dir = dockerfile_dir or _default_dockerfile_dir()
        self._host_home = host_home or Path.home()
        self._auth_volume = auth_volume
        self._network_mode = network_mode
        self._network_policy = network_policy or NetworkPolicy()

    def _has_auth_volume(self) -> bool:
        probe = subprocess.run(
            [DOCKER_BINARY, "volume", "inspect", self._auth_volume],
            capture_output=True,
            timeout=DOCKER_PROBE_TIMEOUT_SECONDS,
            check=False,
        )
        return probe.returncode == 0

    def ensure_ready(self) -> None:
        try:
            probe = subprocess.run(
                [DOCKER_BINARY, "version", "--format", "{{.Server.Version}}"],
                capture_output=True,
                text=True,
                timeout=DOCKER_PROBE_TIMEOUT_SECONDS,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise SandboxUnavailableError("docker binary unavailable") from exc
        if probe.returncode != 0 or not probe.stdout.strip():
            raise SandboxUnavailableError("docker daemon is not running")

        inspect = subprocess.run(
            [DOCKER_BINARY, "image", "inspect", self._image],
            capture_output=True,
            timeout=DOCKER_PROBE_TIMEOUT_SECONDS,
            check=False,
        )
        if inspect.returncode == 0:
            return

        if not (self._dockerfile_dir / "Dockerfile").is_file():
            raise SandboxUnavailableError(f"missing Dockerfile in {self._dockerfile_dir}")
        build = subprocess.run(
            [DOCKER_BINARY, "build", "-t", self._image, str(self._dockerfile_dir)],
            capture_output=True,
            text=True,
            timeout=DOCKER_BUILD_TIMEOUT_SECONDS,
            check=False,
        )
        if build.returncode != 0:
            raise SandboxUnavailableError("failed to build sandbox image")

    def _prepare_state_copies(self, state_root: Path) -> tuple[Path | None, Path | None]:
        cfg_src = self._host_home / ".config" / "opencode"
        share_src = self._host_home / ".local" / "share" / "opencode"
        cfg_copy = _copy_selected_files(cfg_src, state_root / "config", CONFIG_FILE_NAMES)
        share_copy = _copy_selected_files(share_src, state_root / "share", (AUTH_FILE_NAME,))
        return cfg_copy, share_copy

    def _timeout_result(
        self,
        exc: subprocess.TimeoutExpired,
        elapsed: float,
        net_events: tuple[NetworkEvent, ...] = (),
    ) -> AgentInvocationResult:
        partial_out = exc.stdout if isinstance(exc.stdout, str) else ""
        lines = tuple(partial_out.splitlines()) + tuple(ev.to_recording_line() for ev in net_events)
        metrics = parse_opencode_jsonl(lines)
        return AgentInvocationResult(
            exit_code=-1,
            timed_out=True,
            budget_exceeded=False,
            duration_s=elapsed,
            steps=metrics.steps,
            tokens_in=metrics.tokens_in,
            tokens_out=metrics.tokens_out,
            tokens_reasoning=metrics.tokens_reasoning,
            cost_usd_est=metrics.cost_usd_est,
            recording_lines=lines,
            error_detail="timeout",
        )

    def run(
        self,
        workdir: Path,
        prompt: str,
        model: str,
        budget: BudgetLimits,
    ) -> AgentInvocationResult:
        state_root = Path(tempfile.mkdtemp(prefix=STATE_TMP_PREFIX))
        container_name = f"agentfit-{uuid.uuid4().hex[:12]}"
        start = time.monotonic()
        proxy: EgressProxyServer | None = None
        net_events: tuple[NetworkEvent, ...] = ()
        try:
            cfg_copy, share_copy = self._prepare_state_copies(state_root)
            volume = self._auth_volume if self._has_auth_volume() else None
            proxy_port: int | None = None
            if self._network_mode == NETWORK_MODE_MODEL_API_ONLY:
                proxy = EgressProxyServer(policy=self._network_policy, bind_host=PROXY_BIND_ALL)
                proxy_port = proxy.start()
            command = _build_docker_command(
                container_name,
                self._image,
                workdir,
                model,
                cfg_copy,
                share_copy,
                volume,
                proxy_port=proxy_port,
            )
            try:
                completed = subprocess.run(
                    command,
                    input=prompt,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=budget.max_seconds,
                    check=False,
                )
            except subprocess.TimeoutExpired as exc:
                self._force_remove(container_name)
                if proxy is not None:
                    net_events = proxy.events
                return self._timeout_result(exc, time.monotonic() - start, net_events)
            finally:
                if proxy is not None:
                    net_events = proxy.events
                    proxy.stop()
        finally:
            shutil.rmtree(state_root, ignore_errors=True)

        elapsed = time.monotonic() - start
        lines = tuple(completed.stdout.splitlines()) + tuple(
            ev.to_recording_line() for ev in net_events
        )
        metrics = parse_opencode_jsonl(lines)
        exceeded = metrics.steps > budget.max_steps or metrics.cost_usd_est > budget.max_total_usd
        error_detail = metrics.error_detail
        if completed.returncode != 0 and error_detail is None:
            error_detail = (completed.stderr or "").strip()[:200] or f"exit={completed.returncode}"
        return AgentInvocationResult(
            exit_code=completed.returncode,
            timed_out=False,
            budget_exceeded=exceeded,
            duration_s=elapsed,
            steps=metrics.steps,
            tokens_in=metrics.tokens_in,
            tokens_out=metrics.tokens_out,
            tokens_reasoning=metrics.tokens_reasoning,
            cost_usd_est=metrics.cost_usd_est,
            recording_lines=lines,
            error_detail=error_detail,
        )

    def _force_remove(self, container_name: str) -> None:
        subprocess.run(
            [DOCKER_BINARY, "rm", "-f", container_name],
            capture_output=True,
            timeout=DOCKER_KILL_TIMEOUT_SECONDS,
            check=False,
        )
