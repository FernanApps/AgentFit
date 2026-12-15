"""Domain models for agent execution, budgets and grading."""

from dataclasses import dataclass

STATUS_RESOLVED = "resolved"
STATUS_PARTIAL = "partial"
STATUS_FAILED_TESTS = "failed_tests"
STATUS_TIMEOUT = "timeout"
STATUS_BUDGET_EXCEEDED = "budget_exceeded"
STATUS_AGENT_ERROR = "agent_error"
STATUS_WORKSPACE_ERROR = "workspace_error"

FLAG_MODIFIED_TESTS = "modified_test_files"
FLAG_TOUCHED_FORBIDDEN = "touched_forbidden_scope"

DEFAULT_MAX_MINUTES = 10
DEFAULT_MAX_STEPS = 50
DEFAULT_MAX_TOTAL_USD = 1.0
DEFAULT_GRADING_TIMEOUT_SECONDS = 300


@dataclass(frozen=True)
class BudgetLimits:
    """Mandatory safety limits for every agent execution (rule B6)."""

    max_seconds: int
    max_steps: int
    max_total_usd: float

    def is_valid(self) -> bool:
        return self.max_seconds >= 10 and self.max_steps >= 1 and self.max_total_usd >= 0.0


@dataclass(frozen=True)
class AgentInvocationResult:
    """Raw outcome returned by an AgentRunner implementation."""

    exit_code: int
    timed_out: bool
    budget_exceeded: bool
    duration_s: float
    steps: int
    tokens_in: int
    tokens_out: int
    cost_usd_est: float
    tokens_reasoning: int = 0
    recording_lines: tuple[str, ...] = ()
    error_detail: str | None = None


@dataclass(frozen=True)
class GradeVerdict:
    """Deterministic grading verdict after restoring hidden tests."""

    status: str
    fail_to_pass_ok: bool
    pass_to_pass_ok: bool
    out_of_scope_edits: tuple[str, ...]
    hacking_flags: tuple[str, ...]


@dataclass(frozen=True)
class RunRecord:
    """Serializable execution record saved as run.json (plan section 7.4)."""

    task_id: str
    agent: str
    model: str
    run_index: int
    status: str
    fail_to_pass_ok: bool
    pass_to_pass_ok: bool
    out_of_scope_edits: tuple[str, ...]
    hacking_flags: tuple[str, ...]
    changed_files: tuple[str, ...]
    duration_s: float
    steps: int
    tokens_in: int
    tokens_out: int
    cost_usd_est: float
    recording: str
    agent_patch: str
    tokens_reasoning: int = 0
    error_detail: str | None = None
