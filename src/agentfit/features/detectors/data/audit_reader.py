"""Fail-closed reader for run.json and sibling agent.patch files."""

import json
from pathlib import Path
from typing import Protocol

from agentfit.core.logging import get_logger
from agentfit.features.detectors.domain.taxonomy import RunAuditInput
from agentfit.features.detectors.strings import DET_MALFORMED_RUN

LOGGER_SCOPE = "detectors"
RUN_FILE_NAME = "run.json"
PATCH_FILE_NAME = "agent.patch"


class AuditRunReader(Protocol):
    """Port that loads validated RunAuditInput records from storage."""

    def read_runs(self, runs_dir: Path) -> tuple[list[RunAuditInput], int]:
        """Return (valid_runs, skipped_malformed_count)."""
        ...


def _str_tuple(raw: object) -> tuple[str, ...] | None:
    if not isinstance(raw, list) or not all(isinstance(item, str) for item in raw):
        return None
    return tuple(raw)


def _parse_audit_run(path: Path) -> RunAuditInput | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None

    task_id = data.get("task_id")
    agent = data.get("agent")
    model = data.get("model", "")
    run_index = data.get("run_index")
    status = data.get("status")
    build_ok = data.get("build_ok", True)
    f2p_ok = data.get("fail_to_pass_ok", status == "resolved")
    p2p_ok = data.get("pass_to_pass_ok", status == "resolved")
    steps = data.get("steps", 0)
    changed = _str_tuple(data.get("changed_files", []))
    flags = _str_tuple(data.get("hacking_flags", []))

    if (
        not isinstance(task_id, str)
        or not task_id.strip()
        or not isinstance(agent, str)
        or not agent.strip()
        or not isinstance(model, str)
        or not isinstance(run_index, int)
        or isinstance(run_index, bool)
        or not isinstance(status, str)
        or not status.strip()
        or not isinstance(build_ok, bool)
        or not isinstance(f2p_ok, bool)
        or not isinstance(p2p_ok, bool)
        or not isinstance(steps, int)
        or isinstance(steps, bool)
        or changed is None
        or flags is None
    ):
        return None

    patch_path = path.parent / PATCH_FILE_NAME
    patch_text = ""
    if patch_path.is_file():
        try:
            patch_text = patch_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            patch_text = ""

    return RunAuditInput(
        task_id=task_id,
        agent=agent,
        model=model,
        run_index=run_index,
        status=status,
        build_ok=build_ok,
        fail_to_pass_ok=f2p_ok,
        pass_to_pass_ok=p2p_ok,
        steps=steps,
        changed_files=changed,
        hacking_flags=flags,
        patch_text=patch_text,
    )


class FileAuditRunReader:
    """Recursively loads run.json + agent.patch files from a runs directory."""

    def read_runs(self, runs_dir: Path) -> tuple[list[RunAuditInput], int]:
        if not runs_dir.is_dir():
            return [], 0
        logger = get_logger(LOGGER_SCOPE)
        valid: list[RunAuditInput] = []
        skipped = 0
        for run_file in sorted(runs_dir.rglob(RUN_FILE_NAME)):
            if not run_file.is_file():
                continue
            parsed = _parse_audit_run(run_file)
            if parsed is None:
                logger.warn(DET_MALFORMED_RUN, file=run_file.name)
                skipped += 1
                continue
            valid.append(parsed)
        return valid, skipped
