"""History-free snapshot workspace built with `git archive` (no `.git` exposed to agent)."""

import io
import re
import shutil
import subprocess
import tarfile
import tempfile
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path

from agentfit.shared.domain.task import COMMIT_ID_PATTERN
from agentfit.shared.domain.workspace import WorkspaceError

GIT_BINARY = "git"
GIT_TIMEOUT_SECONDS = 120
SNAPSHOT_PREFIX = "agentfit-run-"
BASELINE_DIR_NAME = "baseline"
WORK_DIR_NAME = "work"
IGNORED_DIR_NAMES: frozenset[str] = frozenset({"__pycache__", ".pytest_cache", ".mypy_cache"})
IGNORED_SUFFIXES: tuple[str, ...] = (".pyc", ".pyo")
_COMMIT_RE = re.compile(COMMIT_ID_PATTERN)


def _is_ignored(rel_parts: tuple[str, ...]) -> bool:
    if any(part in IGNORED_DIR_NAMES for part in rel_parts):
        return True
    return bool(rel_parts) and rel_parts[-1].endswith(IGNORED_SUFFIXES)


def _snapshot_files(root: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for item in root.rglob("*"):
        if not item.is_file():
            continue
        rel = item.relative_to(root)
        if _is_ignored(rel.parts):
            continue
        files[rel.as_posix()] = item.read_bytes()
    return files


def _safe_extract_tar(raw_tar: bytes, dest: Path) -> None:
    resolved_dest = dest.resolve()
    with tarfile.open(fileobj=io.BytesIO(raw_tar), mode="r:") as archive:
        for member in archive.getmembers():
            if member.islnk() or member.issym():
                continue
            target = (resolved_dest / member.name).resolve()
            if resolved_dest not in target.parents and target != resolved_dest:
                raise WorkspaceError("archive member escapes destination")
        archive.extractall(path=resolved_dest)  # noqa: S202


class GitSnapshotWorkspace:
    """Isolated directory without `.git`, paired with a clean baseline copy."""

    def __init__(self, baseline: Path, work: Path) -> None:
        self._baseline = baseline
        self._work = work

    @property
    def path(self) -> Path:
        return self._work

    def changed_files(self) -> tuple[str, ...]:
        before = _snapshot_files(self._baseline)
        after = _snapshot_files(self._work)
        all_paths = set(before) | set(after)
        changed = [path for path in all_paths if before.get(path) != after.get(path)]
        return tuple(sorted(changed))

    def diff_patch(self) -> bytes:
        command = [
            GIT_BINARY,
            "diff",
            "--no-index",
            "--no-color",
            str(self._baseline),
            str(self._work),
        ]
        try:
            result = subprocess.run(
                command, capture_output=True, timeout=GIT_TIMEOUT_SECONDS, check=False
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise WorkspaceError("failed to compute agent diff") from exc
        # `git diff --no-index` exits 0 when identical and 1 when differences exist.
        if result.returncode not in (0, 1):
            raise WorkspaceError("git diff --no-index failed")
        return result.stdout

    def restore_and_apply_tests(
        self,
        hidden_test_files: Sequence[str],
        tests_patch: Path,
    ) -> None:
        resolved_work = self._work.resolve()
        for rel_path in hidden_test_files:
            work_target = (resolved_work / rel_path).resolve()
            base_target = (self._baseline.resolve() / rel_path).resolve()
            if resolved_work not in work_target.parents:
                raise WorkspaceError(f"invalid test path: {rel_path}")
            if base_target.is_file():
                work_target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(base_target, work_target)
            elif work_target.exists():
                work_target.unlink()

        command = [
            GIT_BINARY,
            "-c",
            "core.autocrlf=false",
            "-c",
            "core.eol=lf",
            "apply",
            "--whitespace=nowarn",
            str(tests_patch.resolve()),
        ]
        try:
            result = subprocess.run(
                command,
                cwd=self._work,
                capture_output=True,
                timeout=GIT_TIMEOUT_SECONDS,
                check=False,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise WorkspaceError("failed to apply hidden tests patch") from exc
        if result.returncode != 0:
            raise WorkspaceError("hidden tests patch did not apply cleanly")


class GitSnapshotWorkspaceFactory:
    """Exports a commit via `git archive` so the agent sees zero git history."""

    @contextmanager
    def create(self, repo_path: Path, commit: str) -> Iterator[GitSnapshotWorkspace]:
        if not _COMMIT_RE.match(commit):
            raise WorkspaceError("invalid commit id")
        root = Path(tempfile.mkdtemp(prefix=SNAPSHOT_PREFIX))
        baseline = root / BASELINE_DIR_NAME
        work = root / WORK_DIR_NAME
        baseline.mkdir()
        try:
            try:
                archived = subprocess.run(
                    [GIT_BINARY, "-C", str(repo_path), "archive", "--format=tar", commit],
                    capture_output=True,
                    timeout=GIT_TIMEOUT_SECONDS,
                    check=False,
                )
                if archived.returncode != 0:
                    raise WorkspaceError("git archive failed")
                _safe_extract_tar(archived.stdout, baseline)
                shutil.copytree(baseline, work)
            except (OSError, subprocess.SubprocessError, tarfile.TarError) as exc:
                raise WorkspaceError("could not export commit snapshot") from exc
            yield GitSnapshotWorkspace(baseline=baseline, work=work)
        finally:
            shutil.rmtree(root, ignore_errors=True)
