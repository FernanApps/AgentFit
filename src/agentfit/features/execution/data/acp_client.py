"""Stdio JSON-RPC 2.0 client for the Agent Client Protocol (PLAN 10.1, 10.5, 11)."""

import contextlib
import json
import os
import queue
import subprocess
import threading
import time
from collections.abc import Mapping, Sequence
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.features.execution.data.acp_protocol import (
    ACP_PROTOCOL_VERSION,
    DIR_IN,
    DIR_OUT,
    DIR_POLICY,
    ERR_METHOD_NOT_FOUND,
    ERR_PERMISSION_DENIED,
    AcpSessionTelemetry,
    build_error_response,
    build_notification,
    build_request,
    build_result_response,
    format_recording_line,
    handle_fs_read,
    handle_fs_write,
)
from agentfit.features.execution.data.acp_registry import (
    AcpAgentSpec,
    get_acp_agent_spec,
    resolve_acp_command,
)
from agentfit.features.execution.domain.acp_policy import evaluate_permission_request
from agentfit.features.execution.domain.models import AgentInvocationResult, BudgetLimits
from agentfit.features.execution.domain.ports import SandboxUnavailableError
from agentfit.features.execution.strings import EXEC_ACP_PERM_DENIED, EXEC_D_ACP_EVENT

LOGGER_SCOPE = "execution"
CLIENT_NAME = "agentfit"
CLIENT_VERSION = "0.0.1"
PROCESS_STOP_TIMEOUT_SECONDS = 3
HANDSHAKE_MAX_SECONDS = 30.0


def _drain_stdout(proc: subprocess.Popen[str], out_queue: "queue.Queue[str | None]") -> None:
    assert proc.stdout is not None
    try:
        for line in proc.stdout:
            out_queue.put(line)
    finally:
        out_queue.put(None)


class _AcpSession:
    """Manages one active JSON-RPC 2.0 ACP subprocess session."""

    def __init__(
        self,
        proc: subprocess.Popen[str],
        workdir: Path,
        budget: BudgetLimits,
        deadline: float,
    ) -> None:
        self._proc = proc
        self._workdir = workdir
        self._budget = budget
        self._deadline = deadline
        self._next_id = 1
        self._recording: list[str] = []
        self._telemetry = AcpSessionTelemetry()
        self._timed_out = False
        self._budget_exceeded = False
        self._session_id: str | None = None
        self._queue: queue.Queue[str | None] = queue.Queue()
        self._reader = threading.Thread(
            target=_drain_stdout,
            args=(proc, self._queue),
            daemon=True,
        )
        self._reader.start()

    @property
    def telemetry(self) -> AcpSessionTelemetry:
        return self._telemetry

    @property
    def recording_lines(self) -> tuple[str, ...]:
        return tuple(self._recording)

    @property
    def timed_out(self) -> bool:
        return self._timed_out

    @property
    def budget_exceeded(self) -> bool:
        return self._budget_exceeded

    def _send(self, payload: Mapping[str, object]) -> None:
        self._recording.append(format_recording_line(DIR_OUT, payload))
        assert self._proc.stdin is not None
        self._proc.stdin.write(json.dumps(payload, ensure_ascii=False) + "\n")
        self._proc.stdin.flush()

    def _next_message(self, cap_seconds: float | None = None) -> dict[str, object] | None:
        remaining = self._deadline - time.monotonic()
        if cap_seconds is not None:
            remaining = min(remaining, cap_seconds)
        if remaining <= 0:
            self._timed_out = True
            return None
        try:
            raw = self._queue.get(timeout=remaining)
        except queue.Empty:
            self._timed_out = True
            return None
        if raw is None:
            return None
        stripped = raw.strip()
        if not stripped:
            return {}
        try:
            parsed = json.loads(stripped)
        except ValueError:
            return {}
        if not isinstance(parsed, dict):
            return {}
        self._recording.append(format_recording_line(DIR_IN, parsed))
        return parsed

    def _handle_server_request(self, message: Mapping[str, object]) -> None:
        req_id = message.get("id")
        method = message.get("method")
        params_raw = message.get("params")
        params: Mapping[str, object] = params_raw if isinstance(params_raw, Mapping) else {}
        if not isinstance(req_id, (int, str)) or not isinstance(method, str):
            return

        if method == "session/request_permission":
            decision = evaluate_permission_request(params, self._workdir)
            self._recording.append(
                format_recording_line(
                    DIR_POLICY,
                    {"method": method, "allowed": decision.allowed, "reason": decision.reason},
                )
            )
            if not decision.allowed:
                self._telemetry.denied_permissions += 1
                get_logger(LOGGER_SCOPE).warn(EXEC_ACP_PERM_DENIED, reason=decision.reason)
            outcome: dict[str, object] = (
                {"outcome": "selected", "optionId": decision.option_id}
                if decision.option_id is not None
                else {"outcome": "cancelled"}
            )
            self._send(build_result_response(req_id, {"outcome": outcome}))
            return

        if method == "fs/read_text_file":
            result = handle_fs_read(params, self._workdir)
            if result is None:
                self._send(build_error_response(req_id, ERR_PERMISSION_DENIED, "Path denied"))
            else:
                self._send(build_result_response(req_id, result))
            return

        if method == "fs/write_text_file":
            result = handle_fs_write(params, self._workdir)
            if result is None:
                self._send(build_error_response(req_id, ERR_PERMISSION_DENIED, "Path denied"))
            else:
                self._send(build_result_response(req_id, result))
            return

        self._send(build_error_response(req_id, ERR_METHOD_NOT_FOUND, f"Unsupported: {method}"))

    def _check_budget(self) -> bool:
        over_steps = self._telemetry.steps > self._budget.max_steps
        over_cost = (
            self._budget.max_total_usd > 0
            and self._telemetry.cost_usd_est > self._budget.max_total_usd
        )
        if not (over_steps or over_cost):
            return False
        self._budget_exceeded = True
        if self._session_id is not None:
            self._send(build_notification("session/cancel", {"sessionId": self._session_id}))
        return True

    def request(
        self,
        method: str,
        params: Mapping[str, object],
        cap_seconds: float | None = None,
    ) -> dict[str, object] | None:
        req_id = self._next_id
        self._next_id += 1
        self._send(build_request(req_id, method, params))

        while True:
            msg = self._next_message(cap_seconds=cap_seconds)
            if msg is None:
                if self._timed_out and self._session_id is not None:
                    self._send(
                        build_notification("session/cancel", {"sessionId": self._session_id})
                    )
                return None
            if not msg:
                continue
            if msg.get("id") == req_id and ("result" in msg or "error" in msg):
                return msg
            if "method" in msg and "id" in msg:
                self._handle_server_request(msg)
            elif msg.get("method") == "session/update":
                notif_params = msg.get("params")
                if isinstance(notif_params, Mapping):
                    self._telemetry.observe_update(notif_params)
                    if self._check_budget():
                        return None

    def run_prompt(self, prompt: str, model: str) -> None:
        logger = get_logger(LOGGER_SCOPE)
        init_resp = self.request(
            "initialize",
            {
                "protocolVersion": ACP_PROTOCOL_VERSION,
                "clientCapabilities": {"fs": {"readTextFile": True, "writeTextFile": True}},
                "clientInfo": {"name": CLIENT_NAME, "version": CLIENT_VERSION},
            },
            cap_seconds=HANDSHAKE_MAX_SECONDS,
        )
        if not self._is_ok(init_resp, "initialize"):
            return

        sess_resp = self.request(
            "session/new",
            {"cwd": str(self._workdir.resolve()), "mcpServers": []},
            cap_seconds=HANDSHAKE_MAX_SECONDS,
        )
        if sess_resp is None or not self._is_ok(sess_resp, "session/new"):
            return
        sess_result = sess_resp["result"]
        assert isinstance(sess_result, Mapping)
        session_id = sess_result.get("sessionId")
        if not isinstance(session_id, str) or not session_id:
            self._telemetry.error_detail = "acp session/new missing sessionId"
            return
        self._session_id = session_id
        logger.debug(EXEC_D_ACP_EVENT, stage="session_created", session_id=session_id)

        if model:
            self._configure_model(session_id, model, sess_result)

        prompt_resp = self.request(
            "session/prompt",
            {"sessionId": session_id, "prompt": [{"type": "text", "text": prompt}]},
        )
        if prompt_resp is not None and self._is_ok(prompt_resp, "session/prompt"):
            result = prompt_resp["result"]
            if isinstance(result, Mapping):
                self._telemetry.observe_prompt_result(result)

    def _configure_model(
        self,
        session_id: str,
        model: str,
        sess_result: Mapping[str, object],
    ) -> None:
        if "models" in sess_result:
            resp = self.request(
                "session/set_model",
                {"sessionId": session_id, "modelId": model},
                cap_seconds=HANDSHAKE_MAX_SECONDS,
            )
            if resp is not None and "error" not in resp:
                return
            if resp is not None:
                err = resp.get("error")
                if not isinstance(err, Mapping) or err.get("code") != ERR_METHOD_NOT_FOUND:
                    return
        self.request(
            "session/set_config_option",
            {"sessionId": session_id, "configId": "model", "value": model},
            cap_seconds=HANDSHAKE_MAX_SECONDS,
        )

    def _is_ok(self, response: dict[str, object] | None, stage: str) -> bool:
        if response is None:
            if not self._timed_out and not self._budget_exceeded:
                self._telemetry.error_detail = f"acp {stage} closed unexpectedly"
            return False
        if "error" in response:
            self._telemetry.error_detail = f"acp {stage} error: {response['error']}"
            return False
        if not isinstance(response.get("result"), Mapping):
            self._telemetry.error_detail = f"acp {stage} invalid result"
            return False
        return True


def _terminate_process(proc: subprocess.Popen[str]) -> int:
    if proc.stdin is not None:
        with contextlib.suppress(OSError):
            proc.stdin.close()
    if proc.poll() is None:
        if os.name == "nt":
            # Kill the full process tree on Windows so shim launchers (e.g. .cmd / venv python)
            # do not leave orphan children holding locks on workdir.
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                capture_output=True,
                timeout=PROCESS_STOP_TIMEOUT_SECONDS,
                check=False,
            )
        else:
            proc.terminate()
        try:
            proc.wait(timeout=PROCESS_STOP_TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=PROCESS_STOP_TIMEOUT_SECONDS)
    for stream in (proc.stdout, proc.stderr):
        if stream is not None:
            with contextlib.suppress(OSError):
                stream.close()
    return proc.returncode if proc.returncode is not None else -1


class AcpAgentRunner:
    """Runs any ACP-compatible coding agent over stdio with a common permission policy."""

    def __init__(
        self,
        agent_name: str,
        command_override: Sequence[str] | None = None,
    ) -> None:
        self._agent_name = agent_name
        self._command_override = tuple(command_override) if command_override is not None else None
        self._spec: AcpAgentSpec | None = get_acp_agent_spec(agent_name)

    def _resolve_command(self) -> list[str]:
        if self._command_override is not None:
            return list(self._command_override)
        if self._spec is None:
            raise SandboxUnavailableError(f"Unknown ACP agent: {self._agent_name}")
        return resolve_acp_command(self._spec)

    def ensure_ready(self) -> None:
        self._resolve_command()

    def run(
        self,
        workdir: Path,
        prompt: str,
        model: str,
        budget: BudgetLimits,
    ) -> AgentInvocationResult:
        command = self._resolve_command()
        start = time.monotonic()
        deadline = start + budget.max_seconds
        try:
            proc = subprocess.Popen(
                command,
                cwd=workdir,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
        except OSError as exc:
            return AgentInvocationResult(
                exit_code=-1,
                timed_out=False,
                budget_exceeded=False,
                duration_s=time.monotonic() - start,
                steps=0,
                tokens_in=0,
                tokens_out=0,
                cost_usd_est=0.0,
                error_detail=str(exc),
            )

        session = _AcpSession(proc, workdir, budget, deadline)
        try:
            session.run_prompt(prompt, model)
        except OSError as exc:
            session.telemetry.error_detail = str(exc)
        finally:
            exit_code = _terminate_process(proc)

        elapsed = time.monotonic() - start
        t = session.telemetry
        error_detail = t.error_detail
        if session.timed_out and error_detail is None:
            error_detail = "timeout"
        elif session.budget_exceeded and error_detail is None:
            error_detail = "budget_exceeded"
        return AgentInvocationResult(
            exit_code=0 if error_detail is None and not session.timed_out else exit_code or 1,
            timed_out=session.timed_out,
            budget_exceeded=session.budget_exceeded,
            duration_s=elapsed,
            steps=t.steps,
            tokens_in=t.tokens_in,
            tokens_out=t.tokens_out,
            tokens_reasoning=t.tokens_reasoning,
            cost_usd_est=t.cost_usd_est,
            recording_lines=session.recording_lines,
            error_detail=error_detail,
        )
