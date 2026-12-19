"""Safe subprocess execution helper shared by stack adapters."""

import os
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path

from agentfit.core.logging import is_sensitive_key
from agentfit.features.adapters.domain.models import CommandResult

EXIT_CODE_TIMEOUT = 124
EXIT_CODE_OS_ERROR = 127


def sanitized_environment(
    base: Mapping[str, str] | None = None,
    extra: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Return a copy of the environment stripped of sensitive keys."""
    source = os.environ if base is None else base
    env = {key: value for key, value in source.items() if not is_sensitive_key(key)}
    if extra:
        env.update(extra)
    return env


def run_command(
    argv: Sequence[str],
    workdir: Path,
    timeout_seconds: int,
    extra_env: Mapping[str, str] | None = None,
) -> CommandResult:
    """Execute a command without shell interpolation and with an explicit timeout."""
    try:
        completed = subprocess.run(
            list(argv),
            cwd=workdir,
            env=sanitized_environment(extra=extra_env),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return CommandResult(ok=False, exit_code=EXIT_CODE_TIMEOUT, timed_out=True)
    except (OSError, subprocess.SubprocessError) as exc:
        return CommandResult(ok=False, exit_code=EXIT_CODE_OS_ERROR, stderr=str(exc))

    return CommandResult(
        ok=completed.returncode == 0,
        exit_code=completed.returncode,
        stdout=completed.stdout,
        stderr=completed.stderr,
    )
