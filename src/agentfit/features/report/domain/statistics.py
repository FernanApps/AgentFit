"""Statistical helpers: pass@k, task-level bootstrap CIs, and paired comparisons."""

import math
import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

DEFAULT_BOOTSTRAP_ITERATIONS = 10_000
DEFAULT_BOOTSTRAP_SEED = 42
CI_LOWER_PERCENTILE = 0.025
CI_UPPER_PERCENTILE = 0.975
SIGNIFICANCE_ALPHA = 0.05
INCONSISTENCY_MIN_PASS_AT_1 = 0.5
INCONSISTENCY_MIN_GAP = 0.25


@dataclass(frozen=True)
class ConfidenceInterval:
    """95% bootstrap confidence interval."""

    low: float
    high: float


@dataclass(frozen=True)
class PairedComparison:
    """Paired statistical comparison between two (agent, model) pairs on shared tasks."""

    agent_a: str
    model_a: str
    agent_b: str
    model_b: str
    shared_tasks: int
    wins_a: int
    wins_b: int
    ties_pass: int
    ties_fail: int
    diff_pass_all_k: float
    ci_diff: ConfidenceInterval
    mcnemar_p_value: float
    significant: bool


def compute_pass_at_k(total_runs: int, resolved_runs: int, k: int) -> float:
    """Unbiased pass@k estimator: 1 - C(n - c, k) / C(n, k)."""
    if total_runs <= 0 or k <= 0:
        return 0.0
    effective_k = min(k, total_runs)
    if total_runs - resolved_runs < effective_k:
        return 1.0
    return 1.0 - (
        math.comb(total_runs - resolved_runs, effective_k) / math.comb(total_runs, effective_k)
    )


def bootstrap_ci(
    values: Sequence[float],
    iterations: int = DEFAULT_BOOTSTRAP_ITERATIONS,
    seed: int = DEFAULT_BOOTSTRAP_SEED,
) -> ConfidenceInterval:
    """Compute a deterministic 95% percentile bootstrap CI over task-level values."""
    count = len(values)
    if count == 0:
        return ConfidenceInterval(low=0.0, high=0.0)
    first = values[0]
    if count == 1 or all(val == first for val in values):
        rounded = round(first, 4)
        return ConfidenceInterval(low=rounded, high=rounded)

    rng = random.Random(seed)
    means: list[float] = []
    for _ in range(max(1, iterations)):
        sample_sum = sum(values[rng.randrange(count)] for _ in range(count))
        means.append(sample_sum / count)
    means.sort()
    low_idx = int(len(means) * CI_LOWER_PERCENTILE)
    high_idx = min(len(means) - 1, int(len(means) * CI_UPPER_PERCENTILE))
    return ConfidenceInterval(low=round(means[low_idx], 4), high=round(means[high_idx], 4))


def exact_mcnemar_p_value(wins_a: int, wins_b: int) -> float:
    """Exact two-sided binomial (McNemar) p-value on discordant task pairs."""
    discordant = wins_a + wins_b
    if discordant == 0:
        return 1.0
    smaller = min(wins_a, wins_b)
    tail = sum(math.comb(discordant, i) for i in range(smaller + 1)) / float(1 << discordant)
    return round(min(1.0, 2.0 * tail), 4)


def is_inconsistent(pass_at_1: float, pass_all_k: float) -> bool:
    """Flag agents that often pass once but fail to stay consistent across repetitions."""
    return (
        pass_at_1 >= INCONSISTENCY_MIN_PASS_AT_1
        and (pass_at_1 - pass_all_k) >= INCONSISTENCY_MIN_GAP
    )


def compare_two_pairs(
    pair_a: tuple[str, str],
    outcomes_a: Mapping[str, bool],
    pair_b: tuple[str, str],
    outcomes_b: Mapping[str, bool],
    iterations: int = DEFAULT_BOOTSTRAP_ITERATIONS,
    seed: int = DEFAULT_BOOTSTRAP_SEED,
) -> PairedComparison:
    """Compare two (agent, model) pairs strictly on their shared tasks."""
    shared = sorted(set(outcomes_a.keys()) & set(outcomes_b.keys()))
    if not shared:
        return PairedComparison(
            agent_a=pair_a[0],
            model_a=pair_a[1],
            agent_b=pair_b[0],
            model_b=pair_b[1],
            shared_tasks=0,
            wins_a=0,
            wins_b=0,
            ties_pass=0,
            ties_fail=0,
            diff_pass_all_k=0.0,
            ci_diff=ConfidenceInterval(low=0.0, high=0.0),
            mcnemar_p_value=1.0,
            significant=False,
        )

    wins_a = 0
    wins_b = 0
    ties_pass = 0
    ties_fail = 0
    diffs: list[float] = []
    for task_id in shared:
        ok_a = outcomes_a[task_id]
        ok_b = outcomes_b[task_id]
        if ok_a and not ok_b:
            wins_a += 1
            diffs.append(1.0)
        elif ok_b and not ok_a:
            wins_b += 1
            diffs.append(-1.0)
        elif ok_a and ok_b:
            ties_pass += 1
            diffs.append(0.0)
        else:
            ties_fail += 1
            diffs.append(0.0)

    diff_mean = round(sum(diffs) / len(shared), 4)
    ci_diff = bootstrap_ci(diffs, iterations=iterations, seed=seed)
    p_value = exact_mcnemar_p_value(wins_a, wins_b)
    significant = p_value < SIGNIFICANCE_ALPHA
    return PairedComparison(
        agent_a=pair_a[0],
        model_a=pair_a[1],
        agent_b=pair_b[0],
        model_b=pair_b[1],
        shared_tasks=len(shared),
        wins_a=wins_a,
        wins_b=wins_b,
        ties_pass=ties_pass,
        ties_fail=ties_fail,
        diff_pass_all_k=diff_mean,
        ci_diff=ci_diff,
        mcnemar_p_value=p_value,
        significant=significant,
    )
