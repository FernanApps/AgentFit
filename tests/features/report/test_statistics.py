"""Unit tests for pass@k, bootstrap confidence intervals, and paired comparisons."""

from agentfit.features.report.domain.statistics import (
    bootstrap_ci,
    compare_two_pairs,
    compute_pass_at_k,
    exact_mcnemar_p_value,
    is_inconsistent,
)


def test_compute_pass_at_k_matches_unbiased_estimator() -> None:
    assert compute_pass_at_k(0, 0, 1) == 0.0
    assert compute_pass_at_k(3, 0, 1) == 0.0
    assert compute_pass_at_k(3, 3, 1) == 1.0
    assert round(compute_pass_at_k(3, 1, 1), 4) == 0.3333
    assert round(compute_pass_at_k(3, 1, 2), 4) == 0.6667
    assert compute_pass_at_k(3, 1, 3) == 1.0


def test_bootstrap_ci_is_deterministic_and_bounded() -> None:
    assert bootstrap_ci([]).low == 0.0
    assert bootstrap_ci([1.0, 1.0, 1.0]).low == 1.0
    assert bootstrap_ci([1.0, 1.0, 1.0]).high == 1.0

    values = [1.0, 1.0, 1.0, 0.0, 0.0, 1.0, 1.0, 0.0]
    ci_first = bootstrap_ci(values, iterations=2000, seed=42)
    ci_second = bootstrap_ci(values, iterations=2000, seed=42)
    assert ci_first == ci_second
    assert 0.0 <= ci_first.low < 0.625 < ci_first.high <= 1.0


def test_exact_mcnemar_p_value_and_paired_comparison() -> None:
    assert exact_mcnemar_p_value(0, 0) == 1.0
    assert exact_mcnemar_p_value(6, 0) < 0.05
    assert exact_mcnemar_p_value(2, 1) > 0.05

    # Agent A solves 8/8, Agent B solves 1/8 on shared tasks (t9 only in A must be ignored)
    outcomes_a = {f"t{i}": True for i in range(1, 10)}
    outcomes_b = {f"t{i}": (i == 1) for i in range(1, 9)}
    cmp = compare_two_pairs(
        ("agentA", "mA"),
        outcomes_a,
        ("agentB", "mB"),
        outcomes_b,
        iterations=1000,
        seed=42,
    )
    assert cmp.shared_tasks == 8
    assert cmp.wins_a == 7
    assert cmp.wins_b == 0
    assert cmp.ties_pass == 1
    assert cmp.ties_fail == 0
    assert cmp.diff_pass_all_k == 0.875
    assert cmp.mcnemar_p_value < 0.05
    assert cmp.significant is True


def test_paired_comparison_handles_disjoint_tasks() -> None:
    cmp = compare_two_pairs(("a", "m1"), {"t1": True}, ("b", "m2"), {"t2": True})
    assert cmp.shared_tasks == 0
    assert cmp.significant is False
    assert cmp.mcnemar_p_value == 1.0


def test_inconsistency_flag_highlights_large_pass1_to_passk_drop() -> None:
    assert is_inconsistent(0.83, 0.50) is True
    assert is_inconsistent(1.0, 1.0) is False
    assert is_inconsistent(0.30, 0.0) is False
