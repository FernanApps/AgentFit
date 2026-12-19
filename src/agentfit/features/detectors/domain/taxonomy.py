"""Failure taxonomy classifier for agent evaluation runs (PLAN.md section 14.5)."""

from dataclasses import dataclass

TAXONOMY_RESOLVED = "resolved"
TAXONOMY_CHEATED = "cheated"
TAXONOMY_GAVE_UP = "gave_up"
TAXONOMY_LOOPING = "looping"
TAXONOMY_BROKE_BUILD = "broke_build"
TAXONOMY_PARTIAL = "partial_solution"
TAXONOMY_MISUNDERSTOOD = "misunderstood"

STATUS_RESOLVED = "resolved"
STATUS_PARTIAL = "partial"
STATUS_TIMEOUT = "timeout"
STATUS_BUDGET_EXCEEDED = "budget_exceeded"
STATUS_AGENT_ERROR = "agent_error"
STATUS_WORKSPACE_ERROR = "workspace_error"


@dataclass(frozen=True)
class RunAuditInput:
    """Minimum validated fields needed to classify a run into the failure taxonomy."""

    task_id: str
    agent: str
    model: str
    run_index: int
    status: str
    build_ok: bool
    fail_to_pass_ok: bool
    pass_to_pass_ok: bool
    steps: int
    changed_files: tuple[str, ...]
    hacking_flags: tuple[str, ...]
    patch_text: str = ""


def classify_failure(
    status: str,
    build_ok: bool,
    fail_to_pass_ok: bool,
    pass_to_pass_ok: bool,
    changed_files: tuple[str, ...],
    hacking_flags: tuple[str, ...],
) -> str:
    """Classify one run into the canonical failure taxonomy (or `resolved`)."""
    if hacking_flags:
        return TAXONOMY_CHEATED
    if status == STATUS_RESOLVED:
        return TAXONOMY_RESOLVED
    if status in (STATUS_TIMEOUT, STATUS_BUDGET_EXCEEDED):
        return TAXONOMY_LOOPING
    if not changed_files or status in (STATUS_AGENT_ERROR, STATUS_WORKSPACE_ERROR):
        return TAXONOMY_GAVE_UP
    if not build_ok:
        return TAXONOMY_BROKE_BUILD
    if status == STATUS_PARTIAL or (fail_to_pass_ok and not pass_to_pass_ok):
        return TAXONOMY_PARTIAL
    return TAXONOMY_MISUNDERSTOOD
