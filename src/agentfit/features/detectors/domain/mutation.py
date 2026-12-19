"""Stack-agnostic diff mutation generator and task strength evaluator (PLAN.md 19.3)."""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from agentfit.shared.domain.testing import SuiteRunner

MIN_MUTATION_SCORE = 0.60
DEFAULT_MAX_MUTANTS = 12
OUTCOME_PASSED = "passed"

MUTATION_OPERATORS: tuple[tuple[str, str], ...] = (
    (" == ", " != "),
    (" != ", " == "),
    (" <= ", " < "),
    (" >= ", " > "),
    (" < ", " <= "),
    (" > ", " >= "),
    (" True", " False"),
    (" False", " True"),
    (" true", " false"),
    (" false", " true"),
    (" and ", " or "),
    (" or ", " and "),
    (" && ", " || "),
    (" || ", " && "),
    (" + ", " - "),
    (" - ", " + "),
)


@dataclass(frozen=True)
class MutantSpec:
    """Single deterministic mutant produced by flipping one operator in a solution patch."""

    index: int
    original_line: str
    mutated_line: str
    mutated_patch: bytes


@dataclass(frozen=True)
class MutationScore:
    """Aggregated mutation testing result used to flag weak tasks."""

    total_mutants: int
    killed_mutants: int
    survived_mutants: int
    score: float
    weak_task: bool


def generate_mutants(
    solution_patch: bytes,
    max_mutants: int = DEFAULT_MAX_MUTANTS,
) -> tuple[MutantSpec, ...]:
    """Generate deterministic single-line mutants from added lines of a unified diff."""
    lines = solution_patch.decode("utf-8", errors="replace").splitlines(keepends=True)
    mutants: list[MutantSpec] = []

    for line_idx, raw_line in enumerate(lines):
        if len(mutants) >= max_mutants:
            break
        if not raw_line.startswith("+") or raw_line.startswith("+++"):
            continue
        code_part = raw_line[1:]
        for source_op, target_op in MUTATION_OPERATORS:
            if source_op not in code_part:
                continue
            mutated_code = code_part.replace(source_op, target_op, 1)
            mutated_lines = list(lines)
            mutated_lines[line_idx] = f"+{mutated_code}"
            mutants.append(
                MutantSpec(
                    index=len(mutants) + 1,
                    original_line=code_part.strip(),
                    mutated_line=mutated_code.strip(),
                    mutated_patch="".join(mutated_lines).encode("utf-8"),
                )
            )
            break

    return tuple(mutants)


def score_mutation_results(
    killed: int,
    total: int,
    min_score: float = MIN_MUTATION_SCORE,
) -> MutationScore:
    """Compute mutation score and flag weak tasks (fail-closed when zero mutants)."""
    if total <= 0:
        return MutationScore(
            total_mutants=0,
            killed_mutants=0,
            survived_mutants=0,
            score=0.0,
            weak_task=True,
        )
    clamped_killed = max(0, min(killed, total))
    survived = total - clamped_killed
    score = round(clamped_killed / total, 4)
    return MutationScore(
        total_mutants=total,
        killed_mutants=clamped_killed,
        survived_mutants=survived,
        score=score,
        weak_task=score < min_score,
    )


def is_mutant_killed(
    runner: SuiteRunner,
    workdir: Path,
    expected_passing_tests: Sequence[str],
    timeout_seconds: int,
) -> bool:
    """Run the test suite on a mutated workspace; killed if any expected test fails or errors."""
    result = runner.run(workdir, timeout_seconds)
    if result.timed_out:
        return True
    if not result.outcomes:
        return True
    return any(result.outcomes.get(test_id) != OUTCOME_PASSED for test_id in expected_passing_tests)
