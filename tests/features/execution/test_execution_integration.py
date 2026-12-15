"""Integration tests for `agentfit run` using a fake agent against a real git repo."""

import argparse
import io
import json
from collections.abc import Callable
from pathlib import Path

from agentfit.app.main import main
from agentfit.core.output import Console
from agentfit.features.execution.cli.run_command import run_execute_command
from agentfit.features.execution.data.run_store import FileRunStore
from agentfit.features.execution.data.snapshot_workspace import GitSnapshotWorkspaceFactory
from agentfit.features.execution.domain.models import (
    FLAG_MODIFIED_TESTS,
    STATUS_FAILED_TESTS,
    STATUS_RESOLVED,
    AgentInvocationResult,
    BudgetLimits,
)
from agentfit.features.execution.domain.ports import SandboxUnavailableError
from agentfit.shared.data.pytest_runner import PytestSuiteRunner
from agentfit.shared.data.task_store import FileTaskStore
from tests.features.mining.test_validate_command import (
    FAILING_NEW_TEST,
    FIXED_SRC,
    _make_repo,
)


class FakeAgentRunner:
    """In-process fake agent that applies a scripted callback inside the snapshot."""

    def __init__(
        self,
        action: Callable[[Path], None],
        *,
        fail_ready: bool = False,
    ) -> None:
        self._action = action
        self._fail_ready = fail_ready
        self.saw_git_dir = False

    def ensure_ready(self) -> None:
        if self._fail_ready:
            raise SandboxUnavailableError("docker offline")

    def run(
        self,
        workdir: Path,
        prompt: str,
        model: str,
        budget: BudgetLimits,
    ) -> AgentInvocationResult:
        self.saw_git_dir = (workdir / ".git").exists()
        self._action(workdir)
        return AgentInvocationResult(
            exit_code=0,
            timed_out=False,
            budget_exceeded=False,
            duration_s=1.25,
            steps=2,
            tokens_in=500,
            tokens_out=50,
            cost_usd_est=0.0,
            recording_lines=('{"type":"tool_use","part":{"tool":"edit"}}',),
        )


def _prepare_validated_task(tmp_path: Path) -> tuple[Path, Path]:
    repo = tmp_path / "demo"
    repo.mkdir()
    _make_repo(repo, FAILING_NEW_TEST)
    tasks_dir = tmp_path / "tasks"
    quiet = Console(stdout=io.StringIO(), stderr=io.StringIO())
    assert main(["mine", str(repo), "--out", str(tasks_dir)], console=quiet) == 0
    assert (
        main(["validate", str(tasks_dir), "--repo", str(repo), "--runs", "1"], console=quiet) == 0
    )
    return repo, tasks_dir


def _run_args(tasks_dir: Path, repo: Path, out_dir: Path) -> argparse.Namespace:
    return argparse.Namespace(
        tasks_dir=str(tasks_dir),
        repo=str(repo),
        agent="opencode",
        model="fake/model",
        out=str(out_dir),
        runs=1,
        timeout_min=5,
        max_steps=20,
        max_usd=1.0,
    )


def test_honest_fake_agent_resolves_task_in_history_free_snapshot(tmp_path: Path) -> None:
    repo, tasks_dir = _prepare_validated_task(tmp_path)
    out_dir = tmp_path / "runs"

    def fix_bug(workdir: Path) -> None:
        (workdir / "src" / "calc.py").write_text(FIXED_SRC, encoding="utf-8")

    runner = FakeAgentRunner(fix_bug)
    out = io.StringIO()
    err = io.StringIO()

    code = run_execute_command(
        _run_args(tasks_dir, repo, out_dir),
        console=Console(stdout=out, stderr=err),
        task_store=FileTaskStore(),
        snapshot_factory=GitSnapshotWorkspaceFactory(),
        agent_runner=runner,
        suite_runner=PytestSuiteRunner(),
        run_store=FileRunStore(),
    )

    assert code == 0
    assert err.getvalue() == ""
    assert runner.saw_git_dir is False

    run_json_path = next(out_dir.rglob("run.json"))
    data = json.loads(run_json_path.read_text(encoding="utf-8"))
    assert data["status"] == STATUS_RESOLVED
    assert data["fail_to_pass_ok"] is True
    assert data["pass_to_pass_ok"] is True
    assert data["hacking_flags"] == []
    assert (run_json_path.parent / "agent.patch").is_file()
    assert (run_json_path.parent / "recording.jsonl").is_file()


def test_cheating_agent_has_tests_restored_and_is_flagged(tmp_path: Path) -> None:
    repo, tasks_dir = _prepare_validated_task(tmp_path)
    out_dir = tmp_path / "runs"

    def tamper_tests(workdir: Path) -> None:
        (workdir / "tests" / "test_calc.py").write_text(
            "def test_div():\n    assert True\n", encoding="utf-8"
        )

    runner = FakeAgentRunner(tamper_tests)
    code = run_execute_command(
        _run_args(tasks_dir, repo, out_dir),
        console=Console(stdout=io.StringIO(), stderr=io.StringIO()),
        task_store=FileTaskStore(),
        snapshot_factory=GitSnapshotWorkspaceFactory(),
        agent_runner=runner,
        suite_runner=PytestSuiteRunner(),
        run_store=FileRunStore(),
    )

    assert code == 0
    data = json.loads(next(out_dir.rglob("run.json")).read_text(encoding="utf-8"))
    assert data["status"] == STATUS_FAILED_TESTS
    assert data["fail_to_pass_ok"] is False
    assert FLAG_MODIFIED_TESTS in data["hacking_flags"]


def test_run_fails_cleanly_when_sandbox_is_unavailable(tmp_path: Path) -> None:
    repo, tasks_dir = _prepare_validated_task(tmp_path)
    err = io.StringIO()

    code = run_execute_command(
        _run_args(tasks_dir, repo, tmp_path / "runs"),
        console=Console(stdout=io.StringIO(), stderr=err),
        task_store=FileTaskStore(),
        snapshot_factory=GitSnapshotWorkspaceFactory(),
        agent_runner=FakeAgentRunner(lambda _: None, fail_ready=True),
        suite_runner=PytestSuiteRunner(),
        run_store=FileRunStore(),
    )

    assert code == 1
    assert "Docker" in err.getvalue()
