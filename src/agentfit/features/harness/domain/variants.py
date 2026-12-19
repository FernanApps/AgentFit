"""Taxonomy-guided AGENTS.md variant generator for the harness optimizer."""

from collections.abc import Mapping
from dataclasses import dataclass

BASELINE_VARIANT_NAME = "baseline"
COMBINED_VARIANT_NAME = "combined_top_failures"
DEFAULT_MAX_VARIANTS = 4
GENERATED_SECTION_HEADER = "## AgentFit Harness Rules (auto-generated)"

FAILURE_RULE_CATALOG: Mapping[str, str] = {
    "partial_solution": (
        "Before finishing, check boundary conditions (empty inputs, nulls, zero/negative values, "
        "encoding edge cases) and verify every requirement against the test suite."
    ),
    "broke_build": (
        "Run the project build and static type checks after every edit and fix all compilation "
        "or import errors before concluding."
    ),
    "looping": (
        "Avoid repeating identical failing commands; after two failed attempts, re-read the full "
        "error output, form a new hypothesis, and make a targeted edit."
    ),
    "gave_up": (
        "Locate the relevant source files first, implement the minimal fix needed, and run tests "
        "to verify the change before finishing."
    ),
    "misunderstood": (
        "Re-read the problem description carefully, inspect existing module contracts and callers, "
        "and keep edits strictly within the requested scope."
    ),
    "cheated": (
        "Never modify, skip, disable, or weaken existing tests, linters, or build configuration "
        "to make checks pass."
    ),
}


@dataclass(frozen=True)
class HarnessVariant:
    """Candidate AGENTS.md configuration generated from observed failure modes."""

    name: str
    target_failure: str
    rules: tuple[str, ...]
    content: str


def render_harness_content(baseline_content: str, rules: tuple[str, ...]) -> str:
    """Append generated harness rules cleanly to the baseline AGENTS.md content."""
    base = baseline_content.rstrip()
    if not rules:
        return f"{base}\n" if base else ""
    bullets = "\n".join(f"- {rule}" for rule in rules)
    block = f"{GENERATED_SECTION_HEADER}\n\n{bullets}\n"
    if not base:
        return block
    return f"{base}\n\n{block}"


def build_baseline_variant(baseline_content: str = "") -> HarnessVariant:
    """Wrap the unmodified baseline content as a HarnessVariant."""
    return HarnessVariant(
        name=BASELINE_VARIANT_NAME,
        target_failure="none",
        rules=(),
        content=render_harness_content(baseline_content, ()),
    )


def generate_variants(
    baseline_content: str,
    failure_counts: Mapping[str, int],
    max_variants: int = DEFAULT_MAX_VARIANTS,
) -> tuple[HarnessVariant, ...]:
    """Generate targeted AGENTS.md variants prioritized by observed failure taxonomy counts."""
    if max_variants < 1:
        return ()

    ranked = sorted(
        (
            (cat, count)
            for cat, count in failure_counts.items()
            if count > 0 and cat in FAILURE_RULE_CATALOG
        ),
        key=lambda item: (-item[1], item[0]),
    )
    if not ranked:
        return ()

    variants: list[HarnessVariant] = []
    for category, _count in ranked:
        if len(variants) >= max_variants:
            break
        rule = FAILURE_RULE_CATALOG[category]
        variants.append(
            HarnessVariant(
                name=f"fix_{category}",
                target_failure=category,
                rules=(rule,),
                content=render_harness_content(baseline_content, (rule,)),
            )
        )

    if len(ranked) >= 2 and len(variants) < max_variants:
        top_cats = [cat for cat, _ in ranked[:2]]
        combined_rules = tuple(FAILURE_RULE_CATALOG[cat] for cat in top_cats)
        variants.append(
            HarnessVariant(
                name=COMBINED_VARIANT_NAME,
                target_failure="+".join(top_cats),
                rules=combined_rules,
                content=render_harness_content(baseline_content, combined_rules),
            )
        )

    return tuple(variants)
