"""Python / pytest stack adapter."""

import sys
from pathlib import Path

from agentfit.features.adapters.data.command_exec import run_command
from agentfit.features.adapters.domain.models import ADAPTER_PYTHON, CommandResult
from agentfit.shared.data.pytest_runner import PytestSuiteRunner
from agentfit.shared.domain.testing import SuiteRun

PYTHON_DOCKER_IMAGE = "agentfit-opencode-python:2.4.1"
PYTHON_MARKER_FILES: tuple[str, ...] = (
    "pyproject.toml",
    "pytest.ini",
    "setup.py",
    "setup.cfg",
    "requirements.txt",
)
PYTHON_TEST_PATTERNS: tuple[str, ...] = (
    "**/test_*.py",
    "**/*_test.py",
    "**/tests/**/*.py",
)
PYTHON_EXCLUDE_PATTERNS: tuple[str, ...] = (
    "**/.venv/**",
    "**/__pycache__/**",
    "**/build/**",
    "**/dist/**",
    "**/.pytest_cache/**",
    "**/.mypy_cache/**",
    "**/.ruff_cache/**",
)
PYTHON_HACKING_PATTERNS: tuple[str, ...] = (
    "@pytest.mark.skip",
    "@pytest.mark.xfail",
    "pytest.skip(",
    "@unittest.skip",
    "# noqa",
    "# type: ignore",
)


class PythonPytestAdapter:
    """StackAdapter implementation for Python repositories using pytest."""

    def __init__(self, python_executable: str | None = None) -> None:
        self._python = python_executable or sys.executable
        self._runner = PytestSuiteRunner(python_executable=self._python)

    @property
    def name(self) -> str:
        return ADAPTER_PYTHON

    def detect(self, repo: Path) -> bool:
        return any((repo / marker).is_file() for marker in PYTHON_MARKER_FILES)

    def docker_image(self) -> str:
        return PYTHON_DOCKER_IMAGE

    def prepare(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        if (workdir / "uv.lock").is_file():
            return run_command(["uv", "sync", "--frozen"], workdir, timeout_seconds)
        if (workdir / "requirements.txt").is_file():
            return run_command(
                [self._python, "-m", "pip", "install", "-r", "requirements.txt"],
                workdir,
                timeout_seconds,
            )
        return CommandResult(ok=True, exit_code=0)

    def build(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        return run_command([self._python, "-m", "compileall", "-q", "."], workdir, timeout_seconds)

    def run_tests(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        return self._runner.run(workdir, timeout_seconds)

    def run(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        return self.run_tests(workdir, timeout_seconds)

    def lint(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        return run_command([self._python, "-m", "ruff", "check", "."], workdir, timeout_seconds)

    def test_file_patterns(self) -> tuple[str, ...]:
        return PYTHON_TEST_PATTERNS

    def exclude_patterns(self) -> tuple[str, ...]:
        return PYTHON_EXCLUDE_PATTERNS

    def hacking_patterns(self) -> tuple[str, ...]:
        return PYTHON_HACKING_PATTERNS
