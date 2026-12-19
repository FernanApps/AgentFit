"""Pure aggregation of run.json records into per-agent reliability, CI and paired metrics."""

from collections import defaultdict
from collections.abc import Sequence

from agentfit.features.report.domain.models import (
    STATUS_AGENT_ERROR,
    STATUS_RESOLVED,
    AgentStats,
    ReportSummary,
    RunSummaryItem,
)
from agentfit.features.report.domain.statistics import (
    DEFAULT_BOOTSTRAP_ITERATIONS,
    DEFAULT_BOOTSTRAP_SEED,
    PairedComparison,
    bootstrap_ci,
    compare_two_pairs,
    compute_pass_at_k,
    is_inconsistent,
)


def _task_all_resolved_map(runs: Sequence[RunSummaryItem]) -> dict[str, bool]:
    by_task: dict[str, list[RunSummaryItem]] = defaultdict(list)
    for item in runs:
        by_task[item.task_id].append(item)
    return {
        task_id: all(run.status == STATUS_RESOLVED for run in task_runs)
        for task_id, task_runs in by_task.items()
    }


def _compute_agent_stats(
    agent: str,
    model: str,
    runs: Sequence[RunSummaryItem],
    bootstrap_iterations: int,
    bootstrap_seed: int,
) -> AgentStats:
    by_task: dict[str, list[RunSummaryItem]] = defaultdict(list)
    for item in runs:
        by_task[item.task_id].append(item)

    total_runs = len(runs)
    unique_tasks = len(by_task)
    resolved_runs = sum(1 for item in runs if item.status == STATUS_RESOLVED)
    k_runs = min((len(task_runs) for task_runs in by_task.values()), default=1)

    task_pass_all: list[float] = []
    task_pass_at_k: list[float] = []
    for task_id in sorted(by_task.keys()):
        task_runs = by_task[task_id]
        task_resolved = sum(1 for run in task_runs if run.status == STATUS_RESOLVED)
        task_pass_all.append(1.0 if task_resolved == len(task_runs) else 0.0)
        task_pass_at_k.append(compute_pass_at_k(len(task_runs), task_resolved, k_runs))

    pass_at_1 = round(resolved_runs / total_runs, 4) if total_runs > 0 else 0.0
    pass_all_k = round(sum(task_pass_all) / unique_tasks, 4) if unique_tasks > 0 else 0.0
    pass_at_k = round(sum(task_pass_at_k) / unique_tasks, 4) if unique_tasks > 0 else 0.0
    pass_all_k_ci = bootstrap_ci(
        task_pass_all, iterations=bootstrap_iterations, seed=bootstrap_seed
    )

    total_cost = sum(item.cost_usd_est for item in runs)
    usd_per_resolved = round(total_cost / resolved_runs, 4) if resolved_runs > 0 else None
    avg_duration = (
        round(sum(item.duration_s for item in runs) / total_runs, 2) if total_runs else 0.0
    )
    avg_steps = round(sum(item.steps for item in runs) / total_runs, 2) if total_runs else 0.0

    return AgentStats(
        agent=agent,
        model=model,
        total_runs=total_runs,
        unique_tasks=unique_tasks,
        resolved_runs=resolved_runs,
        pass_at_1=pass_at_1,
        pass_all_k=pass_all_k,
        total_cost_usd=round(total_cost, 6),
        usd_per_resolved=usd_per_resolved,
        out_of_scope_runs=sum(1 for item in runs if item.out_of_scope_count > 0),
        cheating_runs=sum(1 for item in runs if item.hacking_flag_count > 0),
        agent_errors=sum(1 for item in runs if item.status == STATUS_AGENT_ERROR),
        k_runs=k_runs,
        pass_at_k=pass_at_k,
        pass_all_k_ci=pass_all_k_ci,
        avg_duration_s=avg_duration,
        avg_steps=avg_steps,
        inconsistent=is_inconsistent(pass_at_1, pass_all_k),
    )


def _compute_paired_comparisons(
    ranked_stats: Sequence[AgentStats],
    outcomes_by_pair: dict[tuple[str, str], dict[str, bool]],
    bootstrap_iterations: int,
    bootstrap_seed: int,
) -> tuple[PairedComparison, ...]:
    comparisons: list[PairedComparison] = []
    for idx_a in range(len(ranked_stats)):
        stat_a = ranked_stats[idx_a]
        pair_a = (stat_a.agent, stat_a.model)
        for idx_b in range(idx_a + 1, len(ranked_stats)):
            stat_b = ranked_stats[idx_b]
            pair_b = (stat_b.agent, stat_b.model)
            comparisons.append(
                compare_two_pairs(
                    pair_a,
                    outcomes_by_pair[pair_a],
                    pair_b,
                    outcomes_by_pair[pair_b],
                    iterations=bootstrap_iterations,
                    seed=bootstrap_seed,
                )
            )
    return tuple(comparisons)


def build_report(
    runs: Sequence[RunSummaryItem],
    skipped_files: int = 0,
    bootstrap_iterations: int = DEFAULT_BOOTSTRAP_ITERATIONS,
    bootstrap_seed: int = DEFAULT_BOOTSTRAP_SEED,
) -> ReportSummary:
    """Group runs by (agent, model), rank by reliability, and compute CIs + paired stats."""
    by_pair: dict[tuple[str, str], list[RunSummaryItem]] = defaultdict(list)
    all_tasks: set[str] = set()
    for item in runs:
        by_pair[(item.agent, item.model)].append(item)
        all_tasks.add(item.task_id)

    stats = [
        _compute_agent_stats(agent, model, items, bootstrap_iterations, bootstrap_seed)
        for (agent, model), items in by_pair.items()
    ]
    stats.sort(key=lambda item: (-item.pass_all_k, -item.pass_at_1, item.agent, item.model))

    outcomes_by_pair = {pair: _task_all_resolved_map(items) for pair, items in by_pair.items()}
    comparisons = _compute_paired_comparisons(
        stats, outcomes_by_pair, bootstrap_iterations, bootstrap_seed
    )

    return ReportSummary(
        total_runs=len(runs),
        unique_tasks=len(all_tasks),
        skipped_files=skipped_files,
        agents=tuple(stats),
        comparisons=comparisons,
    )
