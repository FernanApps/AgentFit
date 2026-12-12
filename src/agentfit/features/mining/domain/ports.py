"""Boundary contracts between mining domain and external storage."""

from collections.abc import Sequence
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Protocol

from agentfit.features.mining.domain.models import CommitRecord, SuiteRun
from agentfit.features.mining.domain.task import BuiltTask, TaskSpec


class HistoryReadError(Exception):
    """Raised when git history cannot be read or validated."""


class InvalidRepositoryError(HistoryReadError):
    """Raised when the target path is not a valid git repository."""


class TaskBuildError(Exception):
    """Raised when a task cannot be built or stored safely."""


class WorkspaceError(Exception):
    """Raised when an isolated workspace cannot be created or patched."""


class CommitHistoryReader(Protocol):
    """Port implemented by data layer to fetch non-merge commits."""

    def read_commits(self, repo_path: Path, since: str | None = None) -> list[CommitRecord]:
        """Return commits with file change stats from the target repository."""
        ...


class PatchReader(Protocol):
    """Port that produces a unified diff between two commits for given paths."""

    def read_patch(
        self,
        repo_path: Path,
        parent_sha: str,
        sha: str,
        paths: Sequence[str],
    ) -> bytes:
        """Return the raw patch bytes (kept as bytes to preserve line endings)."""
        ...


class TaskWriter(Protocol):
    """Port that persists a built task and returns its directory."""

    def write(self, out_dir: Path, built: BuiltTask) -> Path:
        """Write task files under out_dir and return the task directory."""
        ...


class TaskSpecStore(Protocol):
    """Port that loads and saves the task.json of an existing task."""

    def load(self, task_dir: Path) -> TaskSpec:
        """Load and validate a task definition (raises TaskBuildError if malformed)."""
        ...

    def save(self, task_dir: Path, spec: TaskSpec) -> None:
        """Overwrite the task definition."""
        ...


class Workspace(Protocol):
    """Isolated checkout of a repository at a given commit."""

    @property
    def path(self) -> Path:
        """Directory of the checkout."""
        ...

    def apply_patch(self, patch_file: Path) -> None:
        """Apply a patch file (raises WorkspaceError on failure)."""
        ...


class WorkspaceFactory(Protocol):
    """Port that creates a temporary workspace and cleans it up on exit."""

    def create(self, repo_path: Path, commit: str) -> AbstractContextManager[Workspace]:
        """Check out commit in an isolated directory."""
        ...


class SuiteRunner(Protocol):
    """Port that runs the project's test suite (implemented per stack)."""

    def run(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        """Run the suite in workdir and return per-test outcomes."""
        ...
