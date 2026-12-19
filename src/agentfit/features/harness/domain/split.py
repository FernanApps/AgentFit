"""Deterministic dev/test dataset splitting to prevent harness overfitting."""

import random
from collections.abc import Sequence
from dataclasses import dataclass

DEFAULT_DEV_RATIO = 0.60
DEFAULT_SPLIT_SEED = 42
MIN_DEV_RATIO = 0.10
MAX_DEV_RATIO = 0.90


@dataclass(frozen=True)
class DatasetSplit:
    """Disjoint dev and test task partitions."""

    dev_tasks: tuple[str, ...]
    test_tasks: tuple[str, ...]


def split_dev_test(
    task_ids: Sequence[str],
    dev_ratio: float = DEFAULT_DEV_RATIO,
    seed: int = DEFAULT_SPLIT_SEED,
) -> DatasetSplit:
    """Split unique task IDs deterministically into disjoint dev (60%) and test (40%) sets."""
    unique = sorted(set(task_ids))
    if not unique:
        return DatasetSplit(dev_tasks=(), test_tasks=())
    if len(unique) == 1:
        return DatasetSplit(dev_tasks=tuple(unique), test_tasks=())

    clamped_ratio = max(MIN_DEV_RATIO, min(MAX_DEV_RATIO, dev_ratio))
    shuffled = list(unique)
    random.Random(seed).shuffle(shuffled)

    dev_count = max(1, min(len(shuffled) - 1, round(len(shuffled) * clamped_ratio)))
    return DatasetSplit(
        dev_tasks=tuple(sorted(shuffled[:dev_count])),
        test_tasks=tuple(sorted(shuffled[dev_count:])),
    )
