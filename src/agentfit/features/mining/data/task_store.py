"""File-based TaskWriter: one directory per task."""

import json
from dataclasses import asdict
from pathlib import Path

from agentfit.features.mining.domain.ports import TaskBuildError
from agentfit.features.mining.domain.task import TASK_FILE, BuiltTask

JSON_INDENT = 2


class FileTaskWriter:
    """Writes task.json, the solution patch and the hidden tests patch."""

    def write(self, out_dir: Path, built: BuiltTask) -> Path:
        root = out_dir.resolve()
        task_dir = (root / built.spec.id).resolve()
        if task_dir.parent != root:
            raise TaskBuildError(built.spec.id)
        task_dir.mkdir(parents=True, exist_ok=True)

        payload = json.dumps(asdict(built.spec), ensure_ascii=False, indent=JSON_INDENT)
        (task_dir / TASK_FILE).write_text(f"{payload}\n", encoding="utf-8", newline="\n")
        (task_dir / built.spec.reference_solution).write_bytes(built.solution_patch)
        (task_dir / built.spec.hidden_tests_patch).write_bytes(built.tests_patch)
        return task_dir
