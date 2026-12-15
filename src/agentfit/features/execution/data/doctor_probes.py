"""Environment probes for `agentfit doctor` (git, Docker, sandbox image, ACP agents)."""

import shutil
import subprocess
from dataclasses import dataclass

from agentfit.features.execution.data.acp_registry import ACP_AGENT_REGISTRY
from agentfit.features.execution.data.docker_opencode import DEFAULT_IMAGE_NAME, DOCKER_BINARY
from agentfit.features.execution.strings import (
    DOCTOR_DETAIL_AGENT_MISSING,
    DOCTOR_DETAIL_DOCKER_DOWN,
    DOCTOR_DETAIL_IMAGE_MISSING,
    DOCTOR_DETAIL_NOT_IN_PATH,
)

PROBE_TIMEOUT_SECONDS = 5


@dataclass(frozen=True)
class DoctorCheck:
    """Result of probing a single external dependency or agent."""

    name: str
    ok: bool
    detail: str
    required: bool = False
    is_agent: bool = False


def _probe_version(executable: str, args: tuple[str, ...]) -> str | None:
    try:
        proc = subprocess.run(
            [executable, *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=PROBE_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    line = (proc.stdout or proc.stderr or "").strip().splitlines()
    return line[0].strip() if line else ""


def _probe_git() -> DoctorCheck:
    exe = shutil.which("git")
    if exe is None:
        return DoctorCheck(name="git", ok=False, detail=DOCTOR_DETAIL_NOT_IN_PATH, required=True)
    ver = _probe_version(exe, ("--version",)) or exe
    return DoctorCheck(name="git", ok=True, detail=ver, required=True)


def _probe_docker() -> tuple[DoctorCheck, DoctorCheck]:
    exe = shutil.which(DOCKER_BINARY)
    if exe is None:
        return (
            DoctorCheck(name="docker", ok=False, detail=DOCTOR_DETAIL_NOT_IN_PATH),
            DoctorCheck(name="docker-image", ok=False, detail=DEFAULT_IMAGE_NAME),
        )
    ver = _probe_version(exe, ("version", "--format", "{{.Server.Version}}"))
    if not ver:
        return (
            DoctorCheck(name="docker", ok=False, detail=DOCTOR_DETAIL_DOCKER_DOWN),
            DoctorCheck(name="docker-image", ok=False, detail=DEFAULT_IMAGE_NAME),
        )
    img_ok = _probe_version(exe, ("image", "inspect", "--format", "{{.Id}}", DEFAULT_IMAGE_NAME))
    return (
        DoctorCheck(name="docker", ok=True, detail=f"daemon {ver}"),
        DoctorCheck(
            name="docker-image",
            ok=img_ok is not None,
            detail=(
                DEFAULT_IMAGE_NAME
                if img_ok
                else DOCTOR_DETAIL_IMAGE_MISSING.format(image=DEFAULT_IMAGE_NAME)
            ),
        ),
    )


def _probe_agents() -> list[DoctorCheck]:
    results: list[DoctorCheck] = []
    for name, spec in ACP_AGENT_REGISTRY.items():
        exe = shutil.which(spec.binary)
        if exe is None:
            results.append(
                DoctorCheck(
                    name=f"agent:{name}",
                    ok=False,
                    detail=DOCTOR_DETAIL_AGENT_MISSING.format(binary=spec.binary),
                    is_agent=True,
                )
            )
            continue
        ver = _probe_version(exe, ("--version",))
        detail = ver if ver else exe
        results.append(DoctorCheck(name=f"agent:{name}", ok=True, detail=detail, is_agent=True))
    return results


def run_doctor_checks() -> tuple[DoctorCheck, ...]:
    """Probe git, Docker daemon/image and all registered ACP agents."""
    git_check = _probe_git()
    docker_check, image_check = _probe_docker()
    agent_checks = _probe_agents()
    return (git_check, docker_check, image_check, *agent_checks)
