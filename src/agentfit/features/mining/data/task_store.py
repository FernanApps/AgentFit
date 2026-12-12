"""File-based task storage: writing new tasks and loading/saving task.json."""

import json
import re
from dataclasses import asdict
from pathlib import Path
from typing import Any

from agentfit.features.mining.domain.ports import TaskBuildError
from agentfit.features.mining.domain.task import (
    COMMIT_ID_PATTERN,
    TASK_FILE,
    BuiltTask,
    TaskScope,
    TaskSource,
    TaskSpec,
)

JSON_INDENT = 2
_TASK_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_COMMIT_RE = re.compile(COMMIT_ID_PATTERN)


def _strings(value: Any) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise TaskBuildError("expected a list of strings")
    return tuple(value)


def _text(value: Any) -> str:
    if not isinstance(value, str):
        raise TaskBuildError("expected a string")
    return value


def _file_name(value: Any) -> str:
    name = _text(value)
    if not name or Path(name).name != name:
        raise TaskBuildError("expected a plain file name")
    return name


def _commit(value: Any) -> str:
    commit = _text(value)
    if not _COMMIT_RE.match(commit):
        raise TaskBuildError("invalid commit id")
    return commit


def parse_task_spec(data: Any) -> TaskSpec:
    """Validate raw task.json data; any malformed field invalidates the whole task."""
    try:
        source = data["source"]
        scope = data["scope"]
        task_id = _text(data["id"])
        if not _TASK_ID_RE.match(task_id):
            raise TaskBuildError("invalid task id")
        reason = data.get("invalid_reason")
        return TaskSpec(
            id=task_id,
            source=TaskSource(
                repo_name=_text(source["repo_name"]),
                commit=_commit(source["commit"]),
                parent=_commit(source["parent"]),
                date=_text(source["date"]),
            ),
            category=_text(data["category"]),
            description=_text(data["description"]),
            description_source=_text(data["description_source"]),
            hidden_tests=_strings(data["hidden_tests"]),
            fail_to_pass=_strings(data["fail_to_pass"]),
            pass_to_pass=_strings(data["pass_to_pass"]),
            scope=TaskScope(
                allowed=_strings(scope["allowed"]), forbidden=_strings(scope["forbidden"])
            ),
            reference_solution=_file_name(data["reference_solution"]),
            hidden_tests_patch=_file_name(data["hidden_tests_patch"]),
            difficulty=_text(data["difficulty"]),
            status=_text(data["status"]),
            invalid_reason=None if reason is None else _text(reason),
        )
    except (KeyError, TypeError, AttributeError) as exc:
        raise TaskBuildError("malformed task.json") from exc


class FileTaskStore:
    """Reads and writes task.json inside a task directory."""

    def load(self, task_dir: Path) -> TaskSpec:
        try:
            data = json.loads((task_dir / TASK_FILE).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise TaskBuildError("unreadable task.json") from exc
        return parse_task_spec(data)

    def save(self, task_dir: Path, spec: TaskSpec) -> None:
        payload = json.dumps(asdict(spec), ensure_ascii=False, indent=JSON_INDENT)
        (task_dir / TASK_FILE).write_text(f"{payload}\n", encoding="utf-8", newline="\n")


class FileTaskWriter:
    """Writes task.json, the solution patch and the hidden tests patch."""

    def write(self, out_dir: Path, built: BuiltTask) -> Path:
        root = out_dir.resolve()
        task_dir = (root / built.spec.id).resolve()
        if task_dir.parent != root:
            raise TaskBuildError(built.spec.id)
        task_dir.mkdir(parents=True, exist_ok=True)

        FileTaskStore().save(task_dir, built.spec)
        (task_dir / built.spec.reference_solution).write_bytes(built.solution_patch)
        (task_dir / built.spec.hidden_tests_patch).write_bytes(built.tests_patch)
        return task_dir
