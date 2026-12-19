"""Mining-specific task builder types (re-exports shared TaskSpec contract)."""

from dataclasses import dataclass

from agentfit.shared.domain.task import (
    COMMIT_ID_PATTERN,
    SOLUTION_PATCH_FILE,
    TASK_FILE,
    TASK_STATUS_INVALID,
    TASK_STATUS_UNVALIDATED,
    TASK_STATUS_VALIDATED,
    TESTS_PATCH_FILE,
    TaskScope,
    TaskSource,
    TaskSpec,
)

CATEGORY_BUGFIX = "bugfix"
CATEGORY_UNCLASSIFIED = "unclassified"
DESCRIPTION_SOURCE_COMMIT_MESSAGE = "commit_message"

DIFFICULTY_EASY = "easy"
DIFFICULTY_MEDIUM = "medium"
DIFFICULTY_HARD = "hard"
EASY_MAX_LINES = 30
HARD_MIN_LINES = 100
HARD_MIN_FILES = 4


@dataclass(frozen=True)
class BuiltTask:
    """Task definition plus the two patches that accompany it."""

    spec: TaskSpec
    solution_patch: bytes
    tests_patch: bytes
    description_sanitized: bool = False


__all__ = [
    "BuiltTask",
    "CATEGORY_BUGFIX",
    "CATEGORY_UNCLASSIFIED",
    "COMMIT_ID_PATTERN",
    "DESCRIPTION_SOURCE_COMMIT_MESSAGE",
    "DIFFICULTY_EASY",
    "DIFFICULTY_HARD",
    "DIFFICULTY_MEDIUM",
    "EASY_MAX_LINES",
    "HARD_MIN_FILES",
    "HARD_MIN_LINES",
    "SOLUTION_PATCH_FILE",
    "TASK_FILE",
    "TASK_STATUS_INVALID",
    "TASK_STATUS_UNVALIDATED",
    "TASK_STATUS_VALIDATED",
    "TESTS_PATCH_FILE",
    "TaskScope",
    "TaskSource",
    "TaskSpec",
]
