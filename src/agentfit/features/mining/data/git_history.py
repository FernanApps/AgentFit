"""Git CLI implementation of CommitHistoryReader."""

import subprocess
from datetime import date
from pathlib import Path

from agentfit.features.mining.domain.models import CommitRecord, FileChange
from agentfit.features.mining.domain.ports import HistoryReadError, InvalidRepositoryError

GIT_BINARY = "git"
RECORD_SEPARATOR = "\x1e"
FIELD_SEPARATOR = "\x1f"
GIT_LOG_FORMAT = "%x1e%H%x1f%P%x1f%cs%x1f%s"
HEADER_FIELD_COUNT = 4
NUMSTAT_FIELD_COUNT = 3
BINARY_STAT_MARKER = "-"
GIT_TIMEOUT_SECONDS = 30


def _validate_since(since: str | None) -> str | None:
    if since is None:
        return None
    cleaned = since.strip()
    try:
        date.fromisoformat(cleaned)
    except ValueError as exc:
        raise HistoryReadError(f"Invalid ISO date: {since}") from exc
    return cleaned


def _run_git(repo_path: Path, args: list[str]) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            [GIT_BINARY, "-C", str(repo_path), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=GIT_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise HistoryReadError("Failed to execute git command") from exc


def _parse_numstat_line(line: str) -> FileChange | None:
    parts = line.split("\t", NUMSTAT_FIELD_COUNT - 1)
    if len(parts) != NUMSTAT_FIELD_COUNT:
        return None
    added_raw, deleted_raw, path = parts
    if added_raw == BINARY_STAT_MARKER or deleted_raw == BINARY_STAT_MARKER:
        return None
    try:
        added = int(added_raw)
        deleted = int(deleted_raw)
    except ValueError:
        return None
    if added == 0 and deleted == 0:
        return None
    return FileChange(path=path.strip(), added=added, deleted=deleted)


def _parse_commit_block(block: str) -> CommitRecord | None:
    lines = block.splitlines()
    if not lines:
        return None
    header_fields = lines[0].split(FIELD_SEPARATOR)
    if len(header_fields) != HEADER_FIELD_COUNT:
        return None
    sha, parents_raw, commit_date, subject = header_fields
    parents = [item for item in parents_raw.strip().split(" ") if item]
    files = tuple(
        change
        for stat_line in lines[1:]
        if stat_line.strip() and (change := _parse_numstat_line(stat_line)) is not None
    )
    return CommitRecord(
        sha=sha.strip(),
        parent_sha=parents[0] if parents else "",
        date=commit_date.strip(),
        subject=subject.strip(),
        parent_count=len(parents),
        files=files,
    )


def parse_git_log_output(raw_output: str) -> list[CommitRecord]:
    """Parse structured `git log --numstat` output into CommitRecord items."""
    records: list[CommitRecord] = []
    for block in raw_output.split(RECORD_SEPARATOR):
        if not block.strip():
            continue
        record = _parse_commit_block(block)
        if record is not None:
            records.append(record)
    return records


class GitCommitHistoryReader:
    """Reads non-merge commits and line statistics from a local git repository."""

    def read_commits(self, repo_path: Path, since: str | None = None) -> list[CommitRecord]:
        """Validate the repository and return its non-merge commit history."""
        if not repo_path.exists() or not repo_path.is_dir():
            raise InvalidRepositoryError(str(repo_path))

        check = _run_git(repo_path, ["rev-parse", "--is-inside-work-tree"])
        if check.returncode != 0 or check.stdout.strip().lower() != "true":
            raise InvalidRepositoryError(str(repo_path))

        validated_since = _validate_since(since)
        args = ["log", "--no-merges", "--no-renames", "--numstat", f"--format={GIT_LOG_FORMAT}"]
        if validated_since is not None:
            args.append(f"--since={validated_since}")

        result = _run_git(repo_path, args)
        if result.returncode != 0:
            raise HistoryReadError(result.stderr.strip() or "git log failed")

        return parse_git_log_output(result.stdout)
