"""Deterministic factory queue runner: gates -> PR (never auto-merged by default) -> metrics."""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from agentfit.features.factory.domain.gates import GateOutcome
from agentfit.features.factory.domain.halt import is_halted

ACTION_PR_OPENED = "pr_opened"
ACTION_HALTED = "halted"
ACTION_NEEDS_HUMAN = "needs_human"


@dataclass(frozen=True)
class FactoryTask:
    """One specification/issue queued for the factory."""

    id: str
    title: str
    category: str = "general"


@dataclass(frozen=True)
class FactoryDecision:
    """Recorded decision for a single factory task."""

    task_id: str
    action: str
    reason: str
    pr_opened: bool
    auto_merged: bool
    failed_gates: tuple[str, ...] = ()


@dataclass(frozen=True)
class FactoryMetrics:
    """Summary counters for a factory queue execution (PLAN.md 17.3)."""

    total_tasks: int
    passed_gates: int
    prs_opened: int
    halted_tasks: int
    needs_human: int
    rollbacks: int


@dataclass(frozen=True)
class FactoryRunSummary:
    """Complete result of running a queue of tasks through the factory."""

    metrics: FactoryMetrics
    decisions: tuple[FactoryDecision, ...]


class FactoryTaskExecutor(Protocol):
    """Port that executes one task in an isolated worktree and opens a PR if approved."""

    def execute_and_check_gates(self, task: FactoryTask) -> GateOutcome:
        """Run the agent on task and evaluate all 5 deterministic gates."""
        ...

    def open_pull_request(self, task: FactoryTask, *, auto_merge: bool) -> bool:
        """Open a PR for task (only auto-merging when explicitly allowed)."""
        ...


def run_factory_queue(
    tasks: Sequence[FactoryTask],
    executor: FactoryTaskExecutor,
    state_dir: Path,
    *,
    auto_merge: bool = False,
) -> FactoryRunSummary:
    """Process queued tasks deterministically, honoring --halt and never auto-merging by default."""
    decisions: list[FactoryDecision] = []
    passed_gates = 0
    prs_opened = 0
    halted_tasks = 0
    needs_human = 0
    rollbacks = 0

    for task in tasks:
        halt_state = is_halted(state_dir)
        if halt_state.halted:
            halted_tasks += 1
            decisions.append(
                FactoryDecision(
                    task_id=task.id,
                    action=ACTION_HALTED,
                    reason=halt_state.reason or "halted",
                    pr_opened=False,
                    auto_merged=False,
                )
            )
            continue

        outcome = executor.execute_and_check_gates(task)
        if not outcome.all_passed:
            needs_human += 1
            if outcome.requires_rollback:
                rollbacks += 1
            decisions.append(
                FactoryDecision(
                    task_id=task.id,
                    action=ACTION_NEEDS_HUMAN,
                    reason=f"failed_gates:{','.join(outcome.failed_gates)}",
                    pr_opened=False,
                    auto_merged=False,
                    failed_gates=outcome.failed_gates,
                )
            )
            continue

        passed_gates += 1
        opened = executor.open_pull_request(task, auto_merge=auto_merge)
        if opened:
            prs_opened += 1
        decisions.append(
            FactoryDecision(
                task_id=task.id,
                action=ACTION_PR_OPENED if opened else ACTION_NEEDS_HUMAN,
                reason="all_gates_passed" if opened else "pr_creation_failed",
                pr_opened=opened,
                auto_merged=opened and auto_merge,
            )
        )
        if not opened:
            needs_human += 1

    metrics = FactoryMetrics(
        total_tasks=len(tasks),
        passed_gates=passed_gates,
        prs_opened=prs_opened,
        halted_tasks=halted_tasks,
        needs_human=needs_human,
        rollbacks=rollbacks,
    )
    return FactoryRunSummary(metrics=metrics, decisions=tuple(decisions))
