"""File-based RunStore: persists run.json, agent.patch and recording.jsonl."""

import json
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from agentfit.features.execution.domain.models import RunRecord

RUN_FILE = "run.json"
JSON_INDENT = 2


class FileRunStore:
    """Saves execution artifacts under `<out_dir>/<task_id>/<agent>/<run_index>/`."""

    def save(
        self,
        out_dir: Path,
        record: RunRecord,
        agent_patch: bytes,
        recording_lines: Sequence[str],
    ) -> Path:
        run_dir = out_dir / record.task_id / record.agent / str(record.run_index)
        run_dir.mkdir(parents=True, exist_ok=True)

        payload = json.dumps(asdict(record), ensure_ascii=False, indent=JSON_INDENT)
        (run_dir / RUN_FILE).write_text(f"{payload}\n", encoding="utf-8", newline="\n")
        (run_dir / record.agent_patch).write_bytes(agent_patch)
        recording_body = "\n".join(recording_lines)
        if recording_body:
            recording_body += "\n"
        (run_dir / record.recording).write_text(recording_body, encoding="utf-8", newline="\n")
        return run_dir
