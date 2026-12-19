"""Common StackAdapter protocol shared across all language/build stacks."""

from pathlib import Path
from typing import Protocol

from agentfit.features.adapters.domain.models import CommandResult
from agentfit.shared.domain.testing import SuiteRun


class StackAdapter(Protocol):
    """Contract implemented by every stack adapter (Python, Gradle, npm, ...).

    Also satisfies `SuiteRunner` via `run()` so mining validation and execution
    grading can consume any adapter without knowing the underlying stack.
    """

    @property
    def name(self) -> str:
        """Stable lowercase adapter identifier (e.g. 'python', 'gradle', 'npm')."""
        ...

    def detect(self, repo: Path) -> bool:
        """Return True if the repository matches this stack."""
        ...

    def docker_image(self) -> str:
        """Default Docker image tag for running this stack in isolation."""
        ...

    def prepare(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        """Install or restore cached dependencies inside workdir."""
        ...

    def build(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        """Compile or build the project inside workdir."""
        ...

    def run_tests(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        """Execute the test suite and return per-test outcomes."""
        ...

    def run(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        """Alias of `run_tests` to satisfy the `SuiteRunner` protocol."""
        ...

    def lint(self, workdir: Path, timeout_seconds: int) -> CommandResult:
        """Run static analysis / linter checks inside workdir."""
        ...

    def test_file_patterns(self) -> tuple[str, ...]:
        """Glob patterns identifying test files for this stack."""
        ...

    def exclude_patterns(self) -> tuple[str, ...]:
        """Glob patterns for generated/build artifacts excluded from mining."""
        ...

    def hacking_patterns(self) -> tuple[str, ...]:
        """Stack-specific regex/token markers that hint at test skipping or lint suppression."""
        ...
