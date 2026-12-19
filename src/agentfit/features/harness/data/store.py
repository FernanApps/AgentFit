"""Fail-closed run reader for failure counts and writer for AGENTS.optimized.md."""

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from agentfit.core.logging import get_logger
from agentfit.features.harness.strings import HARN_MALFORMED_RUN

LOGGER_SCOPE = "harness"
RUN_FILE_NAME = "run.json"
OPTIMIZED_AGENTS_FILE = "AGENTS.optimized.md"
OPTIMIZATION_REPORT_FILE = "optimization_report.json"


@dataclass(frozen=True)
class FailureSnapshot:
    """Task IDs and observed failure taxonomy counts read from a runs directory."""

    task_ids: tuple[str, ...]
    failure_counts: dict[str, int]
    total_runs: int
    skipped_files: int


class HarnessRunReader(Protocol):
    """Port that reads failure counts and task IDs from recorded runs."""

    def read_failures(self, runs_dir: Path) -> FailureSnapshot:
        """Scan runs_dir fail-closed and return a FailureSnapshot."""
        ...


def _classify_run_dict(data: dict[str, object]) -> str | None:
    status = data.get("status")
    if not isinstance(status, str) or not status.strip():
        return None
    flags = data.get("hacking_flags", [])
    if isinstance(flags, list) and len(flags) > 0:
        return "cheated"
    if status == "resolved":
        return "resolved"
    if status in ("timeout", "budget_exceeded"):
        return "looping"
    changed = data.get("changed_files", [])
    if status in ("agent_error", "workspace_error") or (isinstance(changed, list) and not changed):
        return "gave_up"
    if data.get("build_ok") is False:
        return "broke_build"
    if status == "partial":
        return "partial_solution"
    return "misunderstood"


class FileHarnessRunReader:
    """Reads run.json files recursively to extract task IDs and failure counts."""

    def read_failures(self, runs_dir: Path) -> FailureSnapshot:
        if not runs_dir.is_dir():
            return FailureSnapshot(task_ids=(), failure_counts={}, total_runs=0, skipped_files=0)

        logger = get_logger(LOGGER_SCOPE)
        task_ids: set[str] = set()
        counts: Counter[str] = Counter()
        total_runs = 0
        skipped = 0

        for run_file in sorted(runs_dir.rglob(RUN_FILE_NAME)):
            if not run_file.is_file():
                continue
            try:
                raw = json.loads(run_file.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                logger.warn(HARN_MALFORMED_RUN, file=run_file.name)
                skipped += 1
                continue
            if not isinstance(raw, dict):
                skipped += 1
                continue
            task_id = raw.get("task_id")
            category = _classify_run_dict(raw)
            if not isinstance(task_id, str) or not task_id.strip() or category is None:
                logger.warn(HARN_MALFORMED_RUN, file=run_file.name)
                skipped += 1
                continue
            task_ids.add(task_id)
            total_runs += 1
            if category != "resolved":
                counts[category] += 1

        return FailureSnapshot(
            task_ids=tuple(sorted(task_ids)),
            failure_counts=dict(counts),
            total_runs=total_runs,
            skipped_files=skipped,
        )


def write_optimized_harness(
    out_dir: Path,
    optimized_content: str,
    report_payload: dict[str, object],
) -> tuple[Path, Path]:
    """Write AGENTS.optimized.md and optimization_report.json to out_dir."""
    out_dir.mkdir(parents=True, exist_ok=True)
    agents_path = out_dir / OPTIMIZED_AGENTS_FILE
    report_path = out_dir / OPTIMIZATION_REPORT_FILE
    agents_path.write_text(optimized_content, encoding="utf-8")
    report_path.write_text(
        json.dumps(report_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return agents_path, report_path
