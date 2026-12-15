"""Pure aggregation of run.json records into per-agent reliability and cost metrics."""

from collections import defaultdict
from collections.abc import Sequence

from agentfit.features.report.domain.models import (
    STATUS_AGENT_ERROR,
    STATUS_RESOLVED,
    AgentStats,
    ReportSummary,
    RunSummaryItem,
)


def _compute_agent_stats(agent: str, model: str, runs: Sequence[RunSummaryItem]) -> AgentStats:
    by_task: dict[str, list[RunSummaryItem]] = defaultdict(list)
    for item in runs:
        by_task[item.task_id].append(item)

    total_runs = len(runs)
    unique_tasks = len(by_task)
    resolved_runs = sum(1 for item in runs if item.status == STATUS_RESOLVED)
    tasks_all_resolved = sum(
        1
        for task_runs in by_task.values()
        if all(run.status == STATUS_RESOLVED for run in task_runs)
    )
    total_cost = sum(item.cost_usd_est for item in runs)
    usd_per_resolved = round(total_cost / resolved_runs, 4) if resolved_runs > 0 else None

    return AgentStats(
        agent=agent,
        model=model,
        total_runs=total_runs,
        unique_tasks=unique_tasks,
        resolved_runs=resolved_runs,
        pass_at_1=round(resolved_runs / total_runs, 4) if total_runs > 0 else 0.0,
        pass_all_k=round(tasks_all_resolved / unique_tasks, 4) if unique_tasks > 0 else 0.0,
        total_cost_usd=round(total_cost, 6),
        usd_per_resolved=usd_per_resolved,
        out_of_scope_runs=sum(1 for item in runs if item.out_of_scope_count > 0),
        cheating_runs=sum(1 for item in runs if item.hacking_flag_count > 0),
        agent_errors=sum(1 for item in runs if item.status == STATUS_AGENT_ERROR),
    )


def build_report(runs: Sequence[RunSummaryItem], skipped_files: int = 0) -> ReportSummary:
    """Group runs by (agent, model) and rank by reliability (pass^k), then pass@1."""
    by_pair: dict[tuple[str, str], list[RunSummaryItem]] = defaultdict(list)
    all_tasks: set[str] = set()
    for item in runs:
        by_pair[(item.agent, item.model)].append(item)
        all_tasks.add(item.task_id)

    stats = [_compute_agent_stats(agent, model, items) for (agent, model), items in by_pair.items()]
    stats.sort(key=lambda item: (-item.pass_all_k, -item.pass_at_1, item.agent, item.model))
    return ReportSummary(
        total_runs=len(runs),
        unique_tasks=len(all_tasks),
        skipped_files=skipped_files,
        agents=tuple(stats),
    )
