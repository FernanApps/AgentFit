"""Boundary contracts specific to the mining feature."""

from collections.abc import Sequence
from pathlib import Path
from typing import Protocol

from agentfit.features.mining.domain.models import CommitRecord
from agentfit.features.mining.domain.task import BuiltTask
from agentfit.shared.domain.task import TaskBuildError, TaskSpecStore
from agentfit.shared.domain.testing import SuiteRunner
from agentfit.shared.domain.workspace import Workspace, WorkspaceError, WorkspaceFactory


class HistoryReadError(Exception):
    """Raised when git history cannot be read or validated."""


class InvalidRepositoryError(HistoryReadError):
    """Raised when the target path is not a valid git repository."""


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


__all__ = [
    "CommitHistoryReader",
    "HistoryReadError",
    "InvalidRepositoryError",
    "PatchReader",
    "SuiteRunner",
    "TaskBuildError",
    "TaskSpecStore",
    "TaskWriter",
    "Workspace",
    "WorkspaceError",
    "WorkspaceFactory",
]
