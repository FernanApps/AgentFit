"""Task validation rules: fail-to-pass, pass-to-pass and stability (plan section 9.3)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from agentfit.features.mining.domain.models import SuiteRun
from agentfit.features.mining.domain.ports import (
    SuiteRunner,
    WorkspaceError,
    WorkspaceFactory,
)
from agentfit.features.mining.domain.task import TaskSpec

OUTCOME_PASSED = "passed"

REASON_TIMEOUT = "timeout"
REASON_FLAKY_BEFORE = "flaky_before"
REASON_FLAKY_AFTER = "flaky_after"
REASON_NO_FAIL_TO_PASS = "no_fail_to_pass"
REASON_WORKSPACE = "workspace_error"

DEFAULT_RUNS = 3
MAX_RUNS = 10
DEFAULT_TIMEOUT_SECONDS = 600


@dataclass(frozen=True)
class ValidationResult:
    """Verdict for one task; reason is None when valid."""

    valid: bool
    reason: str | None
    fail_to_pass: tuple[str, ...] = ()
    pass_to_pass: tuple[str, ...] = ()


def passed_tests(outcomes: Mapping[str, str]) -> frozenset[str]:
    return frozenset(test for test, outcome in outcomes.items() if outcome == OUTCOME_PASSED)


def classify_tests(
    before: Mapping[str, str], after: Mapping[str, str]
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return (fail_to_pass, pass_to_pass); tests missing or erroring before count as failing."""
    before_passed = passed_tests(before)
    after_passed = passed_tests(after)
    return (
        tuple(sorted(after_passed - before_passed)),
        tuple(sorted(after_passed & before_passed)),
    )


def is_stable(runs: Sequence[SuiteRun]) -> bool:
    first = dict(runs[0].outcomes)
    return all(dict(run.outcomes) == first for run in runs[1:])


def _run_many(runner: SuiteRunner, workdir: Path, runs: int, timeout: int) -> list[SuiteRun]:
    results: list[SuiteRun] = []
    for _ in range(runs):
        result = runner.run(workdir, timeout)
        results.append(result)
        if result.timed_out:
            break
    return results


def _judge(before_runs: list[SuiteRun], after_runs: list[SuiteRun]) -> ValidationResult:
    if any(run.timed_out for run in (*before_runs, *after_runs)):
        return ValidationResult(valid=False, reason=REASON_TIMEOUT)
    if not is_stable(before_runs):
        return ValidationResult(valid=False, reason=REASON_FLAKY_BEFORE)
    if not is_stable(after_runs):
        return ValidationResult(valid=False, reason=REASON_FLAKY_AFTER)
    fail_to_pass, pass_to_pass = classify_tests(before_runs[0].outcomes, after_runs[0].outcomes)
    if not fail_to_pass:
        return ValidationResult(valid=False, reason=REASON_NO_FAIL_TO_PASS)
    return ValidationResult(
        valid=True, reason=None, fail_to_pass=fail_to_pass, pass_to_pass=pass_to_pass
    )


def validate_task(
    spec: TaskSpec,
    repo_path: Path,
    task_dir: Path,
    factory: WorkspaceFactory,
    runner: SuiteRunner,
    runs: int = DEFAULT_RUNS,
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS,
) -> ValidationResult:
    """Run the suite `runs` times before and after the solution and judge the task."""
    try:
        with factory.create(repo_path, spec.source.parent) as workspace:
            workspace.apply_patch(task_dir / spec.hidden_tests_patch)
            before = _run_many(runner, workspace.path, runs, timeout_seconds)
            workspace.apply_patch(task_dir / spec.reference_solution)
            after = _run_many(runner, workspace.path, runs, timeout_seconds)
    except WorkspaceError:
        return ValidationResult(valid=False, reason=REASON_WORKSPACE)
    return _judge(before, after)
