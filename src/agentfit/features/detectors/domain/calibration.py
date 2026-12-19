"""LLM judge calibration against human labels using Cohen's kappa (PLAN.md 13.4)."""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

KAPPA_ACCEPTANCE_THRESHOLD = 0.60
MIN_CALIBRATION_SAMPLES = 1


@dataclass(frozen=True)
class CalibrationReport:
    """Agreement metrics between human labels and an automated LLM judge."""

    samples: int
    observed_agreement: float
    expected_agreement: float
    cohen_kappa: float
    accepted: bool


def evaluate_judge_calibration(
    human_labels: Sequence[str],
    judge_labels: Sequence[str],
    threshold: float = KAPPA_ACCEPTANCE_THRESHOLD,
) -> CalibrationReport:
    """Compute observed agreement and Cohen's kappa; fail-closed on empty/mismatched inputs."""
    if not human_labels or len(human_labels) != len(judge_labels):
        return CalibrationReport(
            samples=0,
            observed_agreement=0.0,
            expected_agreement=0.0,
            cohen_kappa=0.0,
            accepted=False,
        )

    total = len(human_labels)
    agreements = sum(1 for h, j in zip(human_labels, judge_labels, strict=True) if h == j)
    observed = agreements / total

    human_counts = Counter(human_labels)
    judge_counts = Counter(judge_labels)
    categories = set(human_counts.keys()) | set(judge_counts.keys())
    expected = sum((human_counts[cat] / total) * (judge_counts[cat] / total) for cat in categories)

    if expected >= 1.0:
        kappa = 1.0 if observed == 1.0 else 0.0
    else:
        kappa = (observed - expected) / (1.0 - expected)

    rounded_kappa = round(kappa, 4)
    return CalibrationReport(
        samples=total,
        observed_agreement=round(observed, 4),
        expected_agreement=round(expected, 4),
        cohen_kappa=rounded_kappa,
        accepted=rounded_kappa >= threshold,
    )
