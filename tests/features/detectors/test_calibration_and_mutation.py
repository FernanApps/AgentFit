"""Unit tests for Cohen's kappa judge calibration and diff mutation testing."""

from pathlib import Path

from agentfit.features.detectors.domain.calibration import evaluate_judge_calibration
from agentfit.features.detectors.domain.mutation import (
    generate_mutants,
    is_mutant_killed,
    score_mutation_results,
)
from agentfit.shared.domain.testing import SuiteRun


class FakeSuiteRunner:
    def __init__(self, outcomes: dict[str, str], timed_out: bool = False) -> None:
        self._outcomes = outcomes
        self._timed_out = timed_out

    def run(self, workdir: Path, timeout_seconds: int) -> SuiteRun:
        return SuiteRun(outcomes=self._outcomes, timed_out=self._timed_out)


def test_cohen_kappa_calibration_perfect_and_reject_weak() -> None:
    perfect = evaluate_judge_calibration(
        ["good", "bad", "ok", "good", "bad"],
        ["good", "bad", "ok", "good", "bad"],
    )
    assert perfect.cohen_kappa == 1.0
    assert perfect.accepted is True

    weak = evaluate_judge_calibration(
        ["good", "good", "bad", "bad"],
        ["good", "bad", "good", "bad"],
    )
    assert weak.cohen_kappa == 0.0
    assert weak.accepted is False

    invalid = evaluate_judge_calibration(["good"], [])
    assert invalid.samples == 0
    assert invalid.accepted is False


def test_generates_mutants_from_solution_diff() -> None:
    patch = (
        b"+++ b/src/calc.py\n"
        b"+def is_valid(x: int) -> bool:\n"
        b"+    if x == 0:\n"
        b"+        return False\n"
        b"+    return x > 0 and True\n"
    )
    mutants = generate_mutants(patch)
    assert len(mutants) == 3
    assert b"+    if x != 0:" in mutants[0].mutated_patch
    assert b"+        return True" in mutants[1].mutated_patch
    assert b"+    return x >= 0 and True" in mutants[2].mutated_patch


def test_scores_mutation_results_and_flags_weak_tasks(tmp_path: Path) -> None:
    strong = score_mutation_results(killed=8, total=10)
    assert strong.score == 0.8
    assert strong.weak_task is False

    weak = score_mutation_results(killed=2, total=10)
    assert weak.score == 0.2
    assert weak.weak_task is True

    empty = score_mutation_results(killed=0, total=0)
    assert empty.weak_task is True

    killed_runner = FakeSuiteRunner({"t1": "failed", "t2": "passed"})
    survived_runner = FakeSuiteRunner({"t1": "passed", "t2": "passed"})
    assert is_mutant_killed(killed_runner, tmp_path, ("t1", "t2"), 10) is True
    assert is_mutant_killed(survived_runner, tmp_path, ("t1", "t2"), 10) is False
