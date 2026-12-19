"""Fail-closed reader that aggregates run.json files into AgentProfile records."""

import json
from collections import defaultdict
from pathlib import Path
from typing import Protocol

from agentfit.core.logging import get_logger
from agentfit.features.router.domain.router import AgentProfile
from agentfit.features.router.strings import RTR_MALFORMED_RUN

LOGGER_SCOPE = "router"
RUN_FILE_NAME = "run.json"
STATUS_RESOLVED = "resolved"


class ProfileReader(Protocol):
    """Port that loads AgentProfile records from storage."""

    def read_profiles(self, runs_dir: Path) -> tuple[list[AgentProfile], int]:
        """Return (profiles, skipped_malformed_files)."""
        ...


def _parse_entry(path: Path) -> tuple[str, str, str, str, float, int] | None:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(raw, dict):
        return None

    task_id = raw.get("task_id")
    agent = raw.get("agent")
    model = raw.get("model", "")
    status = raw.get("status")
    cost = raw.get("cost_usd_est", 0.0)
    flags = raw.get("hacking_flags", [])

    if (
        not isinstance(task_id, str)
        or not task_id.strip()
        or not isinstance(agent, str)
        or not agent.strip()
        or not isinstance(model, str)
        or not isinstance(status, str)
        or not status.strip()
        or not isinstance(cost, (int, float))
        or isinstance(cost, bool)
        or not isinstance(flags, list)
    ):
        return None
    return (task_id, agent, model, status, float(cost), len(flags))


class FileProfileReader:
    """Recursively aggregates run.json files into per-(agent, model) routing profiles."""

    def read_profiles(self, runs_dir: Path) -> tuple[list[AgentProfile], int]:
        if not runs_dir.is_dir():
            return [], 0

        logger = get_logger(LOGGER_SCOPE)
        grouped: dict[tuple[str, str], list[tuple[str, str, float, int]]] = defaultdict(list)
        skipped = 0

        for run_file in sorted(runs_dir.rglob(RUN_FILE_NAME)):
            if not run_file.is_file():
                continue
            parsed = _parse_entry(run_file)
            if parsed is None:
                logger.warn(RTR_MALFORMED_RUN, file=run_file.name)
                skipped += 1
                continue
            task_id, agent, model, status, cost, flag_count = parsed
            grouped[(agent, model)].append((task_id, status, cost, flag_count))

        profiles: list[AgentProfile] = []
        for (agent, model), items in sorted(grouped.items()):
            by_task: dict[str, list[str]] = defaultdict(list)
            for task_id, status, _cost, _flags in items:
                by_task[task_id].append(status)
            total = len(items)
            resolved = sum(1 for _, st, _, _ in items if st == STATUS_RESOLVED)
            tasks_all = sum(
                1 for statuses in by_task.values() if all(s == STATUS_RESOLVED for s in statuses)
            )
            total_cost = sum(cost for _, _, cost, _ in items)
            usd_per_res = round(total_cost / resolved, 4) if resolved > 0 else None
            cheating = sum(1 for _, _, _, fl in items if fl > 0)
            profiles.append(
                AgentProfile(
                    agent=agent,
                    model=model,
                    total_runs=total,
                    pass_at_1=round(resolved / total, 4) if total > 0 else 0.0,
                    pass_all_k=round(tasks_all / len(by_task), 4) if by_task else 0.0,
                    usd_per_resolved=usd_per_res,
                    cheating_runs=cheating,
                )
            )
        return profiles, skipped
