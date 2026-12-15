"""Mining task writer: persists task.json plus solution and hidden test patches."""

from pathlib import Path

from agentfit.features.mining.domain.task import BuiltTask
from agentfit.shared.data.task_store import FileTaskStore
from agentfit.shared.domain.task import TaskBuildError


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
