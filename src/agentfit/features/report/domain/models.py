"""Domain models for evaluation reports."""

from dataclasses import dataclass

from agentfit.features.report.domain.statistics import ConfidenceInterval, PairedComparison

STATUS_RESOLVED = "resolved"
STATUS_AGENT_ERROR = "agent_error"


@dataclass(frozen=True)
class RunSummaryItem:
    """Validated subset of fields read from one run.json file."""

    task_id: str
    agent: str
    model: str
    run_index: int
    status: str
    cost_usd_est: float
    duration_s: float
    steps: int
    out_of_scope_count: int
    hacking_flag_count: int


@dataclass(frozen=True)
class AgentStats:
    """Aggregated reliability, cost and safety metrics for a single agent/model pair."""

    agent: str
    model: str
    total_runs: int
    unique_tasks: int
    resolved_runs: int
    pass_at_1: float
    pass_all_k: float
    total_cost_usd: float
    usd_per_resolved: float | None
    out_of_scope_runs: int
    cheating_runs: int
    agent_errors: int
    k_runs: int = 1
    pass_at_k: float = 0.0
    pass_all_k_ci: ConfidenceInterval = ConfidenceInterval(low=0.0, high=0.0)
    avg_duration_s: float = 0.0
    avg_steps: float = 0.0
    inconsistent: bool = False


@dataclass(frozen=True)
class ReportSummary:
    """Complete aggregated report across all agents found in a runs directory."""

    total_runs: int
    unique_tasks: int
    skipped_files: int
    agents: tuple[AgentStats, ...]
    comparisons: tuple[PairedComparison, ...] = ()
