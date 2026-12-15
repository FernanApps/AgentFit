"""Isolated workspace contract."""

from contextlib import AbstractContextManager
from pathlib import Path
from typing import Protocol


class WorkspaceError(Exception):
    """Raised when an isolated workspace cannot be created or patched."""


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
