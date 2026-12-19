"""Unit and CLI tests for factory quality gates, --halt switch, and PR-only queue."""

import io
import json
from pathlib import Path

from agentfit.app.main import main
from agentfit.core.output import Console
from agentfit.features.factory.domain.gates import GateOutcome
from agentfit.features.factory.domain.halt import clear_halt, is_halted, request_halt
from agentfit.features.factory.domain.queue import (
    ACTION_HALTED,
    ACTION_NEEDS_HUMAN,
    ACTION_PR_OPENED,
    FactoryTask,
    run_factory_queue,
)


class FakeFactoryExecutor:
    def __init__(
        self,
        outcomes: dict[str, GateOutcome],
        halt_after: str | None = None,
        state_dir: Path | None = None,
    ) -> None:
        self._outcomes = outcomes
        self._halt_after = halt_after
        self._state_dir = state_dir
        self.auto_merge_flags: list[bool] = []

    def execute_and_check_gates(self, task: FactoryTask) -> GateOutcome:
        outcome = self._outcomes[task.id]
        if self._halt_after == task.id and self._state_dir is not None:
            request_halt(self._state_dir, "stop mid-queue")
        return outcome

    def open_pull_request(self, task: FactoryTask, *, auto_merge: bool) -> bool:
        self.auto_merge_flags.append(auto_merge)
        return True


def test_factory_queue_enforces_gates_no_auto_merge_and_halt(tmp_path: Path) -> None:
    tasks = [
        FactoryTask("t1", "Passing task"),
        FactoryTask("t2", "Cheating task"),
        FactoryTask("t3", "Should be halted"),
    ]
    executor = FakeFactoryExecutor(
        outcomes={
            "t1": GateOutcome(True, True, True, True, True),
            "t2": GateOutcome(True, True, True, True, False),
            "t3": GateOutcome(True, True, True, True, True),
        },
        halt_after="t2",
        state_dir=tmp_path,
    )

    summary = run_factory_queue(tasks, executor, tmp_path)

    assert summary.metrics.total_tasks == 3
    assert summary.metrics.passed_gates == 1
    assert summary.metrics.prs_opened == 1
    assert summary.metrics.needs_human == 1
    assert summary.metrics.rollbacks == 1
    assert summary.metrics.halted_tasks == 1
    assert executor.auto_merge_flags == [False]
    assert [d.action for d in summary.decisions] == [
        ACTION_PR_OPENED,
        ACTION_NEEDS_HUMAN,
        ACTION_HALTED,
    ]


def test_factory_cli_halt_status_and_resume(tmp_path: Path) -> None:
    out_halt = io.StringIO()
    assert (
        main(
            ["factory", "--state-dir", str(tmp_path), "--halt", "--reason", "manual"],
            console=Console(stdout=out_halt, stderr=io.StringIO()),
        )
        == 0
    )
    assert is_halted(tmp_path).halted is True

    out_status = io.StringIO()
    assert (
        main(
            ["factory", "--state-dir", str(tmp_path), "--json"],
            console=Console(stdout=out_status, stderr=io.StringIO()),
        )
        == 0
    )
    assert json.loads(out_status.getvalue())["halted"] is True

    assert (
        main(
            ["factory", "--state-dir", str(tmp_path), "--resume"],
            console=Console(stdout=io.StringIO(), stderr=io.StringIO()),
        )
        == 0
    )
    assert is_halted(tmp_path).halted is False
    assert clear_halt(tmp_path) is False
