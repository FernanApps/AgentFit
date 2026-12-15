"""Task definition shared by mining (producer) and execution (consumer).

The task.json file is the contract between features; features never import each other.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

TASK_STATUS_UNVALIDATED = "unvalidated"
TASK_STATUS_VALIDATED = "validated"
TASK_STATUS_INVALID = "invalid"
COMMIT_ID_PATTERN = r"^[0-9a-f]{7,64}$"

SOLUTION_PATCH_FILE = "solution.patch"
TESTS_PATCH_FILE = "hidden_tests.patch"
TASK_FILE = "task.json"


class TaskBuildError(Exception):
    """Raised when a task cannot be built, read or stored safely."""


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


class TaskSpecStore(Protocol):
    """Port that loads and saves the task.json of an existing task."""

    def load(self, task_dir: Path) -> TaskSpec:
        """Load and validate a task definition (raises TaskBuildError if malformed)."""
        ...

    def save(self, task_dir: Path, spec: TaskSpec) -> None:
        """Overwrite the task definition."""
        ...
