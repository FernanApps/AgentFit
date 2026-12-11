"""Git CLI implementation of PatchReader (returns raw bytes)."""

import re
import subprocess
from collections.abc import Sequence
from pathlib import Path

from agentfit.features.mining.domain.ports import HistoryReadError

GIT_BINARY = "git"
GIT_TIMEOUT_SECONDS = 30
_SHA_RE = re.compile(r"^[0-9a-f]{7,64}$")


class GitPatchReader:
    """Produces `git diff parent sha -- paths` as unmodified bytes."""

    def read_patch(
        self,
        repo_path: Path,
        parent_sha: str,
        sha: str,
        paths: Sequence[str],
    ) -> bytes:
        if not _SHA_RE.match(parent_sha) or not _SHA_RE.match(sha):
            raise HistoryReadError("Invalid commit id")
        if not paths:
            return b""
        command = [
            GIT_BINARY,
            "-C",
            str(repo_path),
            "diff",
            "--no-color",
            "--no-ext-diff",
            "--no-textconv",
            "--no-renames",
            parent_sha,
            sha,
            "--",
            *paths,
        ]
        try:
            result = subprocess.run(
                command, capture_output=True, timeout=GIT_TIMEOUT_SECONDS, check=False
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise HistoryReadError("Failed to execute git diff") from exc
        if result.returncode != 0:
            raise HistoryReadError("git diff failed")
        return result.stdout
