"""Unit tests for the deterministic paired harness optimizer loop."""

from collections.abc import Mapping

from agentfit.features.harness.domain.optimizer import (
    REASON_ACCEPTED,
    REASON_NOT_IMPROVED,
    REASON_NOT_SIGNIFICANT,
    optimize_harness,
)
from agentfit.features.harness.domain.split import DatasetSplit
from agentfit.features.harness.domain.variants import (
    HarnessVariant,
    build_baseline_variant,
)


class FakeHarnessEvaluator:
    def __init__(self, scores: Mapping[str, Mapping[str, bool]]) -> None:
        self._scores = scores
        self.test_calls: list[str] = []

    def evaluate(self, variant: HarnessVariant, task_ids: tuple[str, ...]) -> Mapping[str, bool]:
        if any(tid.startswith("test_") for tid in task_ids):
            self.test_calls.append(variant.name)
        return self._scores[variant.name]


def test_accepts_statistically_significant_variant_and_validates_test_once() -> None:
    dev = tuple(f"dev_{i}" for i in range(8))
    test = tuple(f"test_{i}" for i in range(4))
    split = DatasetSplit(dev_tasks=dev, test_tasks=test)

    baseline = build_baseline_variant("")
    weak_var = HarnessVariant("weak", "looping", ("r1",), "r1")
    strong_var = HarnessVariant("strong", "partial_solution", ("r2",), "r2")

    # Baseline: 1/8 dev, 1/4 test; weak: 2/8 (not sig); strong: 8/8 dev (p<0.05), 3/4 test
    base_map = {t: (t in ("dev_0", "test_0")) for t in (*dev, *test)}
    weak_map = {t: (t in ("dev_0", "dev_1", "test_0")) for t in (*dev, *test)}
    strong_map = {t: (t != "test_3") for t in (*dev, *test)}

    evaluator = FakeHarnessEvaluator({"baseline": base_map, "weak": weak_map, "strong": strong_map})
    result = optimize_harness(baseline, [weak_var, strong_var], split, evaluator)

    assert result.best_variant_name == "strong"
    assert result.baseline_dev_score == 0.125
    assert result.best_dev_score == 1.0
    assert result.baseline_test_score == 0.25
    assert result.best_test_score == 0.75
    assert result.evaluations[0].reason == REASON_NOT_SIGNIFICANT
    assert result.evaluations[1].reason == REASON_ACCEPTED
    assert evaluator.test_calls == ["baseline", "strong"]


def test_keeps_baseline_when_no_candidate_improves() -> None:
    split = DatasetSplit(dev_tasks=("dev_1", "dev_2"), test_tasks=("test_1",))
    baseline = build_baseline_variant("base")
    worse = HarnessVariant("worse", "gave_up", ("r",), "r")

    evaluator = FakeHarnessEvaluator(
        {
            "baseline": {"dev_1": True, "dev_2": True, "test_1": True},
            "worse": {"dev_1": True, "dev_2": False, "test_1": False},
        }
    )
    result = optimize_harness(baseline, [worse], split, evaluator)

    assert result.best_variant_name == "baseline"
    assert result.evaluations[0].accepted is False
    assert result.evaluations[0].reason == REASON_NOT_IMPROVED
    assert evaluator.test_calls == ["baseline"]
