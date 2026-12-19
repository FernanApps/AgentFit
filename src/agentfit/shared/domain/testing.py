"""Test-suite execution contract (implemented per stack by an adapter)."""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

ADAPTER_AUTO = "auto"
ADAPTER_PYTHON = "python"
ADAPTER_GRADLE = "gradle"
ADAPTER_NPM = "npm"
SUPPORTED_ADAPTERS: tuple[str, ...] = (
    ADAPTER_AUTO,
    ADAPTER_PYTHON,
    ADAPTER_GRADLE,
    ADAPTER_NPM,
)


@dataclass(frozen=True)
class SuiteRun:
    """Outcome of one test-suite execution: test id -> outcome (e.g. "passed")."""

    outcomes: Mapping[str, str]
    timed_out: bool = False


class SuiteRunner(Protocol):
    """Port that runs the project's test suite."""

    def run(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        """Run the suite in workdir and return per-test outcomes."""
        ...
