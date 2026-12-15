"""Boundary contracts for agent execution, isolated snapshots and result storage."""

from collections.abc import Sequence
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Protocol

from agentfit.features.execution.domain.models import (
    AgentInvocationResult,
    BudgetLimits,
    RunRecord,
)


class SandboxUnavailableError(Exception):
    """Raised when the execution sandbox (Docker) is not reachable."""


class IsolatedSnapshot(Protocol):
    """Copy of a repository at a commit with NO `.git` history."""

    @property
    def path(self) -> Path:
        """Directory handed to the agent."""
        ...

    def changed_files(self) -> tuple[str, ...]:
        """Return relative POSIX paths created, modified or deleted by the agent."""
        ...

    def diff_patch(self) -> bytes:
        """Return a unified diff of all changes made by the agent."""
        ...

    def restore_and_apply_tests(
        self,
        hidden_test_files: Sequence[str],
        tests_patch: Path,
    ) -> None:
        """Restore hidden test files to the initial commit state, then apply tests_patch."""
        ...


class SnapshotFactory(Protocol):
    """Creates a history-free isolated snapshot of a commit and cleans it up on exit."""

    def create(self, repo_path: Path, commit: str) -> AbstractContextManager[IsolatedSnapshot]:
        """Export commit into a temporary directory without `.git`."""
        ...


class AgentRunner(Protocol):
    """Port implemented per agent/sandbox to run a single prompt against a workdir."""

    def ensure_ready(self) -> None:
        """Verify runtime prerequisites (raises SandboxUnavailableError if not ready)."""
        ...

    def run(
        self,
        workdir: Path,
        prompt: str,
        model: str,
        budget: BudgetLimits,
    ) -> AgentInvocationResult:
        """Execute the agent inside workdir under the given budget limits."""
        ...


class RunStore(Protocol):
    """Persists run.json, agent.patch and recording.jsonl."""

    def save(
        self,
        out_dir: Path,
        record: RunRecord,
        agent_patch: bytes,
        recording_lines: Sequence[str],
    ) -> Path:
        """Write run artifacts and return the directory containing run.json."""
        ...
