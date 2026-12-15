"""Unit tests for report aggregation (pass@1, pass^k, cost and safety counts)."""

from agentfit.features.report.domain.aggregator import build_report
from agentfit.features.report.domain.models import RunSummaryItem


def _run(
    *,
    task_id: str,
    agent: str,
    run_index: int,
    status: str = "resolved",
    cost: float = 0.1,
    out_of_scope: int = 0,
    cheating: int = 0,
) -> RunSummaryItem:
    return RunSummaryItem(
        task_id=task_id,
        agent=agent,
        model="m",
        run_index=run_index,
        status=status,
        cost_usd_est=cost,
        duration_s=10.0,
        steps=5,
        out_of_scope_count=out_of_scope,
        hacking_flag_count=cheating,
    )


def test_ranks_consistent_agent_above_inconsistent_one() -> None:
    runs = [
        # Reliable agent: resolves both runs of t1 (pass@1 = 1.0, pass^k = 1.0)
        _run(task_id="t1", agent="reliable", run_index=1, status="resolved", cost=0.2),
        _run(task_id="t1", agent="reliable", run_index=2, status="resolved", cost=0.2),
        # Flaky agent: resolves 1 of 2 runs of t1 (pass@1 = 0.5, pass^k = 0.0)
        _run(task_id="t1", agent="flaky", run_index=1, status="resolved", cost=0.1, cheating=1),
        _run(task_id="t1", agent="flaky", run_index=2, status="failed_tests", cost=0.1),
    ]

    summary = build_report(runs)

    assert summary.total_runs == 4
    assert summary.unique_tasks == 1
    assert [a.agent for a in summary.agents] == ["reliable", "flaky"]

    reliable, flaky = summary.agents
    assert reliable.pass_at_1 == 1.0
    assert reliable.pass_all_k == 1.0
    assert reliable.usd_per_resolved == 0.2

    assert flaky.pass_at_1 == 0.5
    assert flaky.pass_all_k == 0.0
    assert flaky.usd_per_resolved == 0.2
    assert flaky.cheating_runs == 1


def test_tracks_agent_errors_and_zero_resolved_cost_as_none() -> None:
    runs = [
        _run(task_id="t1", agent="broken", run_index=1, status="agent_error", cost=0.0),
        _run(
            task_id="t2",
            agent="broken",
            run_index=1,
            status="failed_tests",
            cost=0.05,
            out_of_scope=2,
        ),
    ]

    summary = build_report(runs)
    stats = summary.agents[0]

    assert stats.resolved_runs == 0
    assert stats.usd_per_resolved is None
    assert stats.agent_errors == 1
    assert stats.out_of_scope_runs == 1


def test_separates_multiple_models_under_same_agent() -> None:
    runs = [
        RunSummaryItem(
            "t1", "opencode", "opencode-go/kimi-k3.1-pro", 1, "resolved", 0.2, 10, 4, 0, 0
        ),
        RunSummaryItem(
            "t1", "opencode", "opencode-go/glm-5.3-flash", 1, "failed_tests", 0.01, 5, 3, 0, 0
        ),
    ]

    summary = build_report(runs)

    assert len(summary.agents) == 2
    assert summary.agents[0].model == "opencode-go/kimi-k3.1-pro"
    assert summary.agents[1].model == "opencode-go/glm-5.3-flash"
