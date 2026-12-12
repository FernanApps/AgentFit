"""Domain models for mining candidate tasks from git history."""

from collections.abc import Mapping
from dataclasses import dataclass

DEFAULT_MIN_SRC_LINES = 5
DEFAULT_MAX_SRC_LINES = 200
DEFAULT_MAX_TASKS = 20

# Generic stack-agnostic defaults; stack adapters override these later.
DEFAULT_TEST_PATTERNS: tuple[str, ...] = (
    "*test*",
    "*spec*",
)

DEFAULT_EXCLUDE_PATHS: tuple[str, ...] = (
    "**/generated/**",
    "**/build/**",
    "**/dist/**",
    "**/node_modules/**",
    "**/.venv/**",
    "**/vendor/**",
)


@dataclass(frozen=True)
class FileChange:
    """Single file diff statistics from a commit."""

    path: str
    added: int
    deleted: int

    @property
    def total_lines(self) -> int:
        return self.added + self.deleted


@dataclass(frozen=True)
class CommitRecord:
    """Raw commit metadata and file stats read from git."""

    sha: str
    parent_sha: str
    date: str
    subject: str
    parent_count: int
    files: tuple[FileChange, ...]


@dataclass(frozen=True)
class MiningCriteria:
    """Validated filtering rules for selecting candidate commits."""

    min_src_lines: int = DEFAULT_MIN_SRC_LINES
    max_src_lines: int = DEFAULT_MAX_SRC_LINES
    max_tasks: int = DEFAULT_MAX_TASKS
    since: str | None = None
    test_patterns: tuple[str, ...] = DEFAULT_TEST_PATTERNS
    exclude_paths: tuple[str, ...] = DEFAULT_EXCLUDE_PATHS

    def is_valid(self) -> bool:
        if self.min_src_lines < 1 or self.max_src_lines < self.min_src_lines:
            return False
        if self.max_tasks < 1:
            return False
        return len(self.test_patterns) > 0


@dataclass(frozen=True)
class CandidateCommit:
    """Commit that passed mining filters, annotated with priority score."""

    sha: str
    parent_sha: str
    date: str
    subject: str
    src_files: tuple[str, ...]
    test_files: tuple[str, ...]
    src_lines: int
    test_lines: int
    score: int
    signals: tuple[str, ...]


@dataclass(frozen=True)
class SuiteRun:
    """Outcome of one test-suite execution: test id -> outcome (e.g. "passed")."""

    outcomes: Mapping[str, str]
    timed_out: bool = False
