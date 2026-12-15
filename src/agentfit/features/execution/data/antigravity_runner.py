"""Antigravity CLI runner (`agy -p --mode auto --sandbox --output-format stream-json`)."""

import os
import subprocess
import time
from pathlib import Path

from agentfit.core.logging import is_sensitive_key
from agentfit.features.execution.data.agy_parser import parse_agy_jsonl
from agentfit.features.execution.domain.models import AgentInvocationResult, BudgetLimits
from agentfit.features.execution.domain.ports import SandboxUnavailableError

AGY_BINARY = "agy"
AGY_PROBE_TIMEOUT_SECONDS = 15
SUBPROCESS_TIMEOUT_GRACE_SECONDS = 15


def _safe_env() -> dict[str, str]:
    return {key: value for key, value in os.environ.items() if not is_sensitive_key(key)}


class AntigravityRunner:
    """Runs `agy` non-interactively with `--sandbox` inside a history-free snapshot."""

    def __init__(self, binary: str = AGY_BINARY) -> None:
        self._binary = binary

    def ensure_ready(self) -> None:
        try:
            probe = subprocess.run(
                [self._binary, "--version"],
                capture_output=True,
                text=True,
                timeout=AGY_PROBE_TIMEOUT_SECONDS,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise SandboxUnavailableError("agy CLI is not installed") from exc
        if probe.returncode != 0 or not probe.stdout.strip():
            raise SandboxUnavailableError("agy CLI did not respond")

    def run(
        self,
        workdir: Path,
        prompt: str,
        model: str,
        budget: BudgetLimits,
    ) -> AgentInvocationResult:
        command = [
            self._binary,
            "-p",
            prompt,
            "--model",
            model,
            "--mode",
            "auto",
            "--sandbox",
            "--output-format",
            "stream-json",
            "--print-timeout",
            f"{budget.max_seconds}s",
        ]
        start = time.monotonic()
        try:
            completed = subprocess.run(
                command,
                cwd=workdir,
                env=_safe_env(),
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=budget.max_seconds + SUBPROCESS_TIMEOUT_GRACE_SECONDS,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            elapsed = time.monotonic() - start
            partial_out = exc.stdout if isinstance(exc.stdout, str) else ""
            lines = tuple(partial_out.splitlines())
            metrics = parse_agy_jsonl(lines)
            return AgentInvocationResult(
                exit_code=-1,
                timed_out=True,
                budget_exceeded=False,
                duration_s=elapsed,
                steps=metrics.steps,
                tokens_in=metrics.tokens_in,
                tokens_out=metrics.tokens_out,
                tokens_reasoning=metrics.thinking_tokens,
                cost_usd_est=0.0,
                recording_lines=lines,
                error_detail="timeout",
            )

        elapsed = time.monotonic() - start
        lines = tuple(completed.stdout.splitlines())
        metrics = parse_agy_jsonl(lines)
        exceeded = metrics.steps > budget.max_steps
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
            tokens_reasoning=metrics.thinking_tokens,
            cost_usd_est=0.0,
            recording_lines=lines,
            error_detail=error_detail,
        )
