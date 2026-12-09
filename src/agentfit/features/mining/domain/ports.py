"""Boundary contract for reading commit history from external VCS storage."""

from pathlib import Path
from typing import Protocol

from agentfit.features.mining.domain.models import CommitRecord


class HistoryReadError(Exception):
    """Raised when git history cannot be read or validated."""


class InvalidRepositoryError(HistoryReadError):
    """Raised when the target path is not a valid git repository."""


class CommitHistoryReader(Protocol):
    """Port implemented by data layer to fetch non-merge commits."""

    def read_commits(self, repo_path: Path, since: str | None = None) -> list[CommitRecord]:
        """Return commits with file change stats from the target repository."""
        ...
