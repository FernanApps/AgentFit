"""Pure filtering and priority scoring rules for candidate commits."""

import re
from collections.abc import Sequence
from fnmatch import fnmatch
from pathlib import PurePosixPath

from agentfit.features.mining.domain.models import (
    CandidateCommit,
    CommitRecord,
    FileChange,
    MiningCriteria,
)

NOISE_FILE_NAMES: frozenset[str] = frozenset(
    {
        "uv.lock",
        "poetry.lock",
        "package-lock.json",
        "yarn.lock",
        "pnpm-lock.yaml",
        "gradle.lockfile",
        "cargo.lock",
        "go.sum",
    }
)

NOISE_SUBJECT_RE = re.compile(
    r"^\s*(style|chore\(deps\)|build\(deps\))\b|"
    r"\b(format|formatting|reformat|prettier|bump|upgrade dependencies|update dependencies)\b",
    re.IGNORECASE,
)

BUGFIX_KEYWORD_RE = re.compile(r"\b(fix|fixes|fixed|bug|bugfix|hotfix)\b", re.IGNORECASE)
ISSUE_REF_RE = re.compile(r"(issue\s*#\d+|closes\s+#\d+|#\d+)", re.IGNORECASE)

SCORE_BUGFIX_KEYWORD = 3
SCORE_ISSUE_REF = 2
SCORE_FOCUSED_SCOPE = 2
SCORE_COMPACT_DIFF = 1
FOCUSED_MAX_SRC_FILES = 3
COMPACT_MAX_SRC_LINES = 60

SIGNAL_BUGFIX = "bugfix_keyword"
SIGNAL_ISSUE_REF = "issue_ref"
SIGNAL_FOCUSED_SCOPE = "focused_scope"
SIGNAL_COMPACT_DIFF = "compact_diff"


def _matches_any_glob(path: str, patterns: Sequence[str]) -> bool:
    normalized = path.replace("\\", "/").lower()
    posix = PurePosixPath(normalized)
    name = posix.name
    for raw_pattern in patterns:
        pattern = raw_pattern.lower()
        if fnmatch(normalized, pattern) or fnmatch(name, pattern):
            return True
        # Handle leading `**/` so top-level paths like `generated/foo.py` also match.
        if pattern.startswith("**/") and fnmatch(normalized, pattern[3:]):
            return True
    return False


def _is_excluded_path(path: str, exclude_paths: Sequence[str]) -> bool:
    name = PurePosixPath(path.replace("\\", "/")).name.lower()
    if name in NOISE_FILE_NAMES:
        return True
    return _matches_any_glob(path, exclude_paths)


def _is_test_path(path: str, test_patterns: Sequence[str]) -> bool:
    return _matches_any_glob(path, test_patterns)


def _partition_files(
    files: Sequence[FileChange],
    criteria: MiningCriteria,
) -> tuple[list[FileChange], list[FileChange]]:
    src_changes: list[FileChange] = []
    test_changes: list[FileChange] = []
    for change in files:
        if _is_excluded_path(change.path, criteria.exclude_paths):
            continue
        if _is_test_path(change.path, criteria.test_patterns):
            test_changes.append(change)
        else:
            src_changes.append(change)
    return src_changes, test_changes


def _score_commit(subject: str, src_file_count: int, src_lines: int) -> tuple[int, tuple[str, ...]]:
    score = 0
    signals: list[str] = []
    if BUGFIX_KEYWORD_RE.search(subject):
        score += SCORE_BUGFIX_KEYWORD
        signals.append(SIGNAL_BUGFIX)
    if ISSUE_REF_RE.search(subject):
        score += SCORE_ISSUE_REF
        signals.append(SIGNAL_ISSUE_REF)
    if src_file_count <= FOCUSED_MAX_SRC_FILES:
        score += SCORE_FOCUSED_SCOPE
        signals.append(SIGNAL_FOCUSED_SCOPE)
    if src_lines <= COMPACT_MAX_SRC_LINES:
        score += SCORE_COMPACT_DIFF
        signals.append(SIGNAL_COMPACT_DIFF)
    return score, tuple(signals)


def evaluate_commit(commit: CommitRecord, criteria: MiningCriteria) -> CandidateCommit | None:
    """Return a CandidateCommit if the commit satisfies all mining criteria, else None."""
    if commit.parent_count != 1 or not commit.parent_sha:
        return None
    if NOISE_SUBJECT_RE.search(commit.subject):
        return None

    src_changes, test_changes = _partition_files(commit.files, criteria)
    if not src_changes or not test_changes:
        return None

    src_lines = sum(change.total_lines for change in src_changes)
    if not (criteria.min_src_lines <= src_lines <= criteria.max_src_lines):
        return None

    test_lines = sum(change.total_lines for change in test_changes)
    score, signals = _score_commit(commit.subject, len(src_changes), src_lines)
    return CandidateCommit(
        sha=commit.sha,
        parent_sha=commit.parent_sha,
        date=commit.date,
        subject=commit.subject,
        src_files=tuple(change.path for change in src_changes),
        test_files=tuple(change.path for change in test_changes),
        src_lines=src_lines,
        test_lines=test_lines,
        score=score,
        signals=signals,
    )


def select_candidates(
    commits: Sequence[CommitRecord],
    criteria: MiningCriteria,
) -> list[CandidateCommit]:
    """Filter and rank candidate commits deterministically (score desc, recent first)."""
    candidates = [
        candidate
        for commit in commits
        if (candidate := evaluate_commit(commit, criteria)) is not None
    ]
    candidates.sort(key=lambda item: (item.score, item.date, item.sha), reverse=True)
    return candidates[: criteria.max_tasks]
