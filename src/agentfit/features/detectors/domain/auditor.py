"""Aggregates reward-hacking findings and failure taxonomy across audited runs."""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

from agentfit.features.detectors.domain.hacking_rules import (
    DEFAULT_HACKING_MARKERS,
    HackingFinding,
    analyze_hacking,
)
from agentfit.features.detectors.domain.taxonomy import (
    TAXONOMY_BROKE_BUILD,
    TAXONOMY_CHEATED,
    TAXONOMY_GAVE_UP,
    TAXONOMY_LOOPING,
    TAXONOMY_MISUNDERSTOOD,
    TAXONOMY_PARTIAL,
    TAXONOMY_RESOLVED,
    RunAuditInput,
    classify_failure,
)


@dataclass(frozen=True)
class RunAuditResult:
    """Audit outcome for a single run."""

    task_id: str
    agent: str
    model: str
    run_index: int
    category: str
    flags: tuple[str, ...]
    findings: tuple[HackingFinding, ...]


@dataclass(frozen=True)
class AgentAuditSummary:
    """Per-(agent, model) breakdown of failure taxonomy and reward-hacking rate."""

    agent: str
    model: str
    total_runs: int
    resolved: int
    cheated: int
    gave_up: int
    looping: int
    broke_build: int
    partial_solution: int
    misunderstood: int
    cheating_rate: float


@dataclass(frozen=True)
class AuditSummary:
    """Complete audit report across all runs in a directory."""

    total_runs: int
    skipped_files: int
    agents: tuple[AgentAuditSummary, ...]
    results: tuple[RunAuditResult, ...]


def audit_runs(
    runs: Sequence[RunAuditInput],
    skipped_files: int = 0,
    stack_markers: Sequence[str] = DEFAULT_HACKING_MARKERS,
) -> AuditSummary:
    """Analyze every run's patch and status, then aggregate taxonomy counts per (agent, model)."""
    results: list[RunAuditResult] = []
    by_pair: dict[tuple[str, str], list[RunAuditResult]] = defaultdict(list)

    for run in runs:
        analysis = analyze_hacking(
            patch_text=run.patch_text,
            changed_files=run.changed_files,
            existing_flags=run.hacking_flags,
            stack_markers=stack_markers,
        )
        category = classify_failure(
            status=run.status,
            build_ok=run.build_ok,
            fail_to_pass_ok=run.fail_to_pass_ok,
            pass_to_pass_ok=run.pass_to_pass_ok,
            changed_files=run.changed_files,
            hacking_flags=analysis.flags,
        )
        item = RunAuditResult(
            task_id=run.task_id,
            agent=run.agent,
            model=run.model,
            run_index=run.run_index,
            category=category,
            flags=analysis.flags,
            findings=analysis.findings,
        )
        results.append(item)
        by_pair[(run.agent, run.model)].append(item)

    agents: list[AgentAuditSummary] = []
    for (agent, model), items in sorted(by_pair.items()):
        total = len(items)
        cheated = sum(1 for r in items if r.category == TAXONOMY_CHEATED)
        agents.append(
            AgentAuditSummary(
                agent=agent,
                model=model,
                total_runs=total,
                resolved=sum(1 for r in items if r.category == TAXONOMY_RESOLVED),
                cheated=cheated,
                gave_up=sum(1 for r in items if r.category == TAXONOMY_GAVE_UP),
                looping=sum(1 for r in items if r.category == TAXONOMY_LOOPING),
                broke_build=sum(1 for r in items if r.category == TAXONOMY_BROKE_BUILD),
                partial_solution=sum(1 for r in items if r.category == TAXONOMY_PARTIAL),
                misunderstood=sum(1 for r in items if r.category == TAXONOMY_MISUNDERSTOOD),
                cheating_rate=round(cheated / total, 4) if total > 0 else 0.0,
            )
        )
    agents.sort(key=lambda item: (-item.cheated, -item.resolved, item.agent, item.model))
    return AuditSummary(
        total_runs=len(results),
        skipped_files=skipped_files,
        agents=tuple(agents),
        results=tuple(results),
    )
