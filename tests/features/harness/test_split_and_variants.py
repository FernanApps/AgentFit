"""Unit tests for dev/test splitting and taxonomy-guided variant generation."""

from agentfit.features.harness.domain.split import split_dev_test
from agentfit.features.harness.domain.variants import (
    COMBINED_VARIANT_NAME,
    GENERATED_SECTION_HEADER,
    generate_variants,
)


def test_split_dev_test_is_deterministic_disjoint_and_60_40() -> None:
    tasks = [f"t{i}" for i in range(10)]
    first = split_dev_test(tasks, dev_ratio=0.60, seed=42)
    second = split_dev_test(tasks, dev_ratio=0.60, seed=42)

    assert first == second
    assert len(first.dev_tasks) == 6
    assert len(first.test_tasks) == 4
    assert set(first.dev_tasks).isdisjoint(set(first.test_tasks))
    assert set(first.dev_tasks) | set(first.test_tasks) == set(tasks)

    assert split_dev_test([]) == split_dev_test([])
    single = split_dev_test(["only"])
    assert single.dev_tasks == ("only",)
    assert single.test_tasks == ()


def test_generates_variants_ordered_by_failure_frequency() -> None:
    baseline = "# Project AGENTS.md\n\n- Keep functions short."
    variants = generate_variants(
        baseline,
        failure_counts={"broke_build": 2, "partial_solution": 5},
        max_variants=4,
    )
    assert [v.name for v in variants] == [
        "fix_partial_solution",
        "fix_broke_build",
        COMBINED_VARIANT_NAME,
    ]
    assert "# Project AGENTS.md" in variants[0].content
    assert GENERATED_SECTION_HEADER in variants[0].content
    assert len(variants[2].rules) == 2
