"""Domain models for a benchmark task built from a candidate commit."""

from dataclasses import dataclass

TASK_STATUS_UNVALIDATED = "unvalidated"
TASK_STATUS_VALIDATED = "validated"
TASK_STATUS_INVALID = "invalid"
COMMIT_ID_PATTERN = r"^[0-9a-f]{7,64}$"
CATEGORY_BUGFIX = "bugfix"
CATEGORY_UNCLASSIFIED = "unclassified"
DESCRIPTION_SOURCE_COMMIT_MESSAGE = "commit_message"

SOLUTION_PATCH_FILE = "solution.patch"
TESTS_PATCH_FILE = "hidden_tests.patch"
TASK_FILE = "task.json"

DIFFICULTY_EASY = "easy"
DIFFICULTY_MEDIUM = "medium"
DIFFICULTY_HARD = "hard"
EASY_MAX_LINES = 30
HARD_MIN_LINES = 100
HARD_MIN_FILES = 4


@dataclass(frozen=True)
class TaskSource:
    """Where the task came from, without any machine-specific path."""

    repo_name: str
    commit: str
    parent: str
    date: str


@dataclass(frozen=True)
class TaskScope:
    """Paths the agent may touch and paths it must not touch."""

    allowed: tuple[str, ...]
    forbidden: tuple[str, ...]


@dataclass(frozen=True)
class TaskSpec:
    """Serializable task definition (task.json)."""

    id: str
    source: TaskSource
    category: str
    description: str
    description_source: str
    hidden_tests: tuple[str, ...]
    fail_to_pass: tuple[str, ...]
    pass_to_pass: tuple[str, ...]
    scope: TaskScope
    reference_solution: str
    hidden_tests_patch: str
    difficulty: str
    status: str
    invalid_reason: str | None = None


@dataclass(frozen=True)
class BuiltTask:
    """Task definition plus the two patches that accompany it."""

    spec: TaskSpec
    solution_patch: bytes
    tests_patch: bytes
