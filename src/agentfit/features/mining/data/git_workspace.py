"""Temporary git worktree used to validate tasks in isolation."""

import re
import shutil
import subprocess
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from agentfit.features.mining.domain.ports import WorkspaceError
from agentfit.features.mining.domain.task import COMMIT_ID_PATTERN

GIT_BINARY = "git"
GIT_TIMEOUT_SECONDS = 120
WORKTREE_PREFIX = "agentfit-wt-"
# Keep checkouts byte-identical to the blobs so patches generated from blobs apply cleanly.
GIT_NEUTRAL_CONFIG = ("-c", "core.autocrlf=false", "-c", "core.eol=lf")
_COMMIT_RE = re.compile(COMMIT_ID_PATTERN)


def _git(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess[bytes]:
    command = [GIT_BINARY, *GIT_NEUTRAL_CONFIG, *args]
    try:
        return subprocess.run(
            command,
            cwd=cwd,
            capture_output=True,
            timeout=GIT_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise WorkspaceError("git failed to run") from exc


class GitWorkspace:
    def __init__(self, path: Path) -> None:
        self._path = path

    @property
    def path(self) -> Path:
        return self._path

    def apply_patch(self, patch_file: Path) -> None:
        result = _git(["apply", "--whitespace=nowarn", str(patch_file.resolve())], cwd=self._path)
        if result.returncode != 0:
            raise WorkspaceError("patch does not apply")


class GitWorkspaceFactory:
    """Creates a detached worktree of a commit and removes it afterwards."""

    @contextmanager
    def create(self, repo_path: Path, commit: str) -> Iterator[GitWorkspace]:
        if not _COMMIT_RE.match(commit):
            raise WorkspaceError("invalid commit id")
        directory = Path(tempfile.mkdtemp(prefix=WORKTREE_PREFIX))
        repo = str(repo_path)
        try:
            added = _git(["-C", repo, "worktree", "add", "--detach", str(directory), commit])
            if added.returncode != 0:
                raise WorkspaceError("cannot create worktree")
            yield GitWorkspace(directory)
        finally:
            try:
                _git(["-C", repo, "worktree", "remove", "--force", str(directory)])
                _git(["-C", repo, "worktree", "prune"])
            except WorkspaceError:
                pass
            shutil.rmtree(directory, ignore_errors=True)
