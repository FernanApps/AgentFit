"""Validated reader for run.json files (fail-closed per file, rule A6)."""

import json
from pathlib import Path
from typing import Any

from agentfit.core.logging import get_logger
from agentfit.features.report.domain.models import RunSummaryItem
from agentfit.features.report.strings import REP_MALFORMED_RUN

RUN_FILE_NAME = "run.json"
LOGGER_SCOPE = "report"


def _parse_run_item(raw: Any) -> RunSummaryItem | None:
    if not isinstance(raw, dict):
        return None
    task_id = raw.get("task_id")
    agent = raw.get("agent")
    model = raw.get("model")
    run_index = raw.get("run_index")
    status = raw.get("status")
    cost = raw.get("cost_usd_est")
    duration = raw.get("duration_s")
    steps = raw.get("steps")
    out_of_scope = raw.get("out_of_scope_edits")
    hacking = raw.get("hacking_flags")

    if not (isinstance(task_id, str) and task_id and isinstance(agent, str) and agent):
        return None
    if not (isinstance(model, str) and isinstance(status, str)):
        return None
    if not (isinstance(run_index, int) and not isinstance(run_index, bool)):
        return None
    if not (isinstance(steps, int) and not isinstance(steps, bool)):
        return None
    if not (isinstance(cost, (int, float)) and not isinstance(cost, bool)):
        return None
    if not (isinstance(duration, (int, float)) and not isinstance(duration, bool)):
        return None
    if not (isinstance(out_of_scope, list) and isinstance(hacking, list)):
        return None

    return RunSummaryItem(
        task_id=task_id,
        agent=agent,
        model=model,
        run_index=run_index,
        status=status,
        cost_usd_est=float(cost),
        duration_s=float(duration),
        steps=steps,
        out_of_scope_count=len(out_of_scope),
        hacking_flag_count=len(hacking),
    )


class FileRunReader:
    """Recursively discovers and validates `run.json` files under a directory."""

    def read_runs(self, runs_dir: Path) -> tuple[list[RunSummaryItem], int]:
        if not runs_dir.is_dir():
            return [], 0

        logger = get_logger(LOGGER_SCOPE)
        valid: list[RunSummaryItem] = []
        skipped = 0

        for path in sorted(runs_dir.rglob(RUN_FILE_NAME)):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                logger.warn(REP_MALFORMED_RUN, file=path.name)
                skipped += 1
                continue

            item = _parse_run_item(raw)
            if item is None:
                logger.warn(REP_MALFORMED_RUN, file=path.name)
                skipped += 1
                continue
            valid.append(item)

        return valid, skipped
