"""Deterministic harness optimization loop with dev/test split and paired selection."""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol

from agentfit.features.harness.domain.split import DatasetSplit
from agentfit.features.harness.domain.variants import HarnessVariant

DEFAULT_SIGNIFICANCE_ALPHA = 0.05
REASON_ACCEPTED = "improved_dev_paired"
REASON_NOT_IMPROVED = "no_dev_improvement"
REASON_NOT_SIGNIFICANT = "not_statistically_significant"


class HarnessEvaluator(Protocol):
    """Port that evaluates a HarnessVariant on a set of task IDs -> {task_id: all_runs_passed}."""

    def evaluate(self, variant: HarnessVariant, task_ids: tuple[str, ...]) -> Mapping[str, bool]:
        """Run or replay evaluation for variant on task_ids."""
        ...


@dataclass(frozen=True)
class VariantEvaluation:
    """Dev-set comparison of one candidate variant against the current best harness."""

    variant_name: str
    target_failure: str
    dev_pass_all_k: float
    dev_wins: int
    dev_losses: int
    dev_p_value: float
    accepted: bool
    reason: str


@dataclass(frozen=True)
class OptimizationResult:
    """Complete result of one harness optimization cycle (dev selection + single test check)."""

    baseline_name: str
    best_variant_name: str
    dev_tasks: tuple[str, ...]
    test_tasks: tuple[str, ...]
    baseline_dev_score: float
    best_dev_score: float
    baseline_test_score: float | None
    best_test_score: float | None
    evaluations: tuple[VariantEvaluation, ...]
    optimized_content: str


def _exact_mcnemar_p(wins: int, losses: int) -> float:
    discordant = wins + losses
    if discordant == 0:
        return 1.0
    smaller = min(wins, losses)
    tail = sum(math.comb(discordant, i) for i in range(smaller + 1)) / float(1 << discordant)
    return round(min(1.0, 2.0 * tail), 4)


def _pass_rate(outcomes: Mapping[str, bool], task_ids: tuple[str, ...]) -> float:
    if not task_ids:
        return 0.0
    passed = sum(1 for task_id in task_ids if outcomes.get(task_id, False))
    return round(passed / len(task_ids), 4)


def _paired_wins_losses(
    candidate: Mapping[str, bool],
    incumbent: Mapping[str, bool],
    task_ids: tuple[str, ...],
) -> tuple[int, int]:
    wins = 0
    losses = 0
    for task_id in task_ids:
        cand_ok = candidate.get(task_id, False)
        inc_ok = incumbent.get(task_id, False)
        if cand_ok and not inc_ok:
            wins += 1
        elif inc_ok and not cand_ok:
            losses += 1
    return wins, losses


def optimize_harness(
    baseline: HarnessVariant,
    candidates: Sequence[HarnessVariant],
    split: DatasetSplit,
    evaluator: HarnessEvaluator,
    *,
    alpha: float = DEFAULT_SIGNIFICANCE_ALPHA,
    require_significance: bool = True,
) -> OptimizationResult:
    """Select the best harness on dev_tasks using paired comparison, then validate once on test."""
    baseline_dev = evaluator.evaluate(baseline, split.dev_tasks)
    baseline_dev_score = _pass_rate(baseline_dev, split.dev_tasks)

    best_variant = baseline
    best_dev_outcomes = baseline_dev
    best_dev_score = baseline_dev_score
    evaluations: list[VariantEvaluation] = []

    for candidate in candidates:
        cand_outcomes = evaluator.evaluate(candidate, split.dev_tasks)
        cand_score = _pass_rate(cand_outcomes, split.dev_tasks)
        wins, losses = _paired_wins_losses(cand_outcomes, best_dev_outcomes, split.dev_tasks)
        p_value = _exact_mcnemar_p(wins, losses)

        improved = cand_score > best_dev_score and wins > losses
        significant = (p_value < alpha) if require_significance else True
        if improved and significant:
            accepted = True
            reason = REASON_ACCEPTED
            best_variant = candidate
            best_dev_outcomes = cand_outcomes
            best_dev_score = cand_score
        elif not improved:
            accepted = False
            reason = REASON_NOT_IMPROVED
        else:
            accepted = False
            reason = REASON_NOT_SIGNIFICANT

        evaluations.append(
            VariantEvaluation(
                variant_name=candidate.name,
                target_failure=candidate.target_failure,
                dev_pass_all_k=cand_score,
                dev_wins=wins,
                dev_losses=losses,
                dev_p_value=p_value,
                accepted=accepted,
                reason=reason,
            )
        )

    baseline_test_score: float | None = None
    best_test_score: float | None = None
    if split.test_tasks:
        baseline_test_score = _pass_rate(
            evaluator.evaluate(baseline, split.test_tasks), split.test_tasks
        )
        if best_variant.name == baseline.name:
            best_test_score = baseline_test_score
        else:
            best_test_score = _pass_rate(
                evaluator.evaluate(best_variant, split.test_tasks), split.test_tasks
            )

    return OptimizationResult(
        baseline_name=baseline.name,
        best_variant_name=best_variant.name,
        dev_tasks=split.dev_tasks,
        test_tasks=split.test_tasks,
        baseline_dev_score=baseline_dev_score,
        best_dev_score=best_dev_score,
        baseline_test_score=baseline_test_score,
        best_test_score=best_test_score,
        evaluations=tuple(evaluations),
        optimized_content=best_variant.content,
    )
