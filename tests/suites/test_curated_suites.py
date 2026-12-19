"""Validates curated reference suite manifests under `suites/`."""

import json
from pathlib import Path

SUITES_DIR = Path(__file__).resolve().parents[2] / "suites"
REQUIRED_SUITE_KEYS = {"suite_id", "version", "adapter", "created_at", "tasks"}
REQUIRED_TASK_KEYS = {"id", "category", "difficulty", "title", "focus"}


def test_curated_suites_are_valid_and_unique() -> None:
    manifests = sorted(SUITES_DIR.glob("*/suite.json"))
    assert len(manifests) >= 2

    seen_ids: set[str] = set()
    for manifest in manifests:
        data = json.loads(manifest.read_text(encoding="utf-8"))
        assert REQUIRED_SUITE_KEYS.issubset(data.keys())
        tasks = data["tasks"]
        assert isinstance(tasks, list) and len(tasks) >= 5
        for task in tasks:
            assert REQUIRED_TASK_KEYS.issubset(task.keys())
            task_id = task["id"]
            assert task_id not in seen_ids
            seen_ids.add(task_id)
