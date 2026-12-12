"""Pytest implementation of SuiteRunner (the Python stack adapter)."""

import os
import re
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

from agentfit.core.logging import is_sensitive_key
from agentfit.features.mining.domain.models import SuiteRun

SUMMARY_MARKER = "short test summary info"
_RESULT_RE = re.compile(r"^(PASSED|FAILED|ERROR) (\S.*?)(?: - .*)?$")
_OUTCOME_BY_LABEL = {"PASSED": "passed", "FAILED": "failed", "ERROR": "error"}
PYTEST_ARGS = (
    "-m",
    "pytest",
    "-p",
    "no:cacheprovider",
    "-q",
    "--tb=no",
    "-rA",
    "--continue-on-collection-errors",
)
SOURCE_DIR_NAME = "src"


def parse_pytest_summary(output: str) -> dict[str, str]:
    """Parse the `-rA` summary; only text after the last marker is trusted.

    Test output printed earlier could imitate result lines, so it is ignored.
    """
    lines = output.splitlines()
    marker_indexes = [i for i, line in enumerate(lines) if SUMMARY_MARKER in line]
    if not marker_indexes:
        return {}
    outcomes: dict[str, str] = {}
    for line in lines[marker_indexes[-1] + 1 :]:
        match = _RESULT_RE.match(line.strip())
        if match is not None:
            outcomes[match.group(2)] = _OUTCOME_BY_LABEL[match.group(1)]
    return outcomes


def build_environment(workdir: Path, base: Mapping[str, str]) -> dict[str, str]:
    """Copy of the environment without sensitive variables, with the worktree on PYTHONPATH."""
    env = {key: value for key, value in base.items() if not is_sensitive_key(key)}
    paths = [str(workdir / SOURCE_DIR_NAME), str(workdir)]
    existing = env.get("PYTHONPATH")
    env["PYTHONPATH"] = os.pathsep.join([*paths, existing] if existing else paths)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    return env


class PytestSuiteRunner:
    """Runs `python -m pytest` inside a workspace and returns per-test outcomes."""

    def __init__(self, python_executable: str | None = None) -> None:
        self._python = python_executable or sys.executable

    def run(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        try:
            result = subprocess.run(
                [self._python, *PYTEST_ARGS],
                cwd=workdir,
                env=build_environment(workdir, os.environ),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_seconds,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return SuiteRun(outcomes={}, timed_out=True)
        except (OSError, subprocess.SubprocessError):
            return SuiteRun(outcomes={})
        return SuiteRun(outcomes=parse_pytest_summary(result.stdout))
