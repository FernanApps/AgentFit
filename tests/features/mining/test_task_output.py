"""Integration test: `agentfit mine --out` writes tasks whose patches really apply."""

import io
import json
from pathlib import Path

from agentfit.app.main import main
from agentfit.core.output import Console
from tests.features.mining.test_git_history import _git, _init_sample_repo


def test_mine_out_writes_task_with_applicable_patches(tmp_path: Path) -> None:
    repo = tmp_path / "sample-repo"
    repo.mkdir()
    _init_sample_repo(repo)
    out_dir = tmp_path / "tasks"
    out = io.StringIO()

    exit_code = main(
        ["mine", str(repo), "--out", str(out_dir)],
        console=Console(stdout=out, stderr=io.StringIO()),
    )

    assert exit_code == 0
    assert "Tareas guardadas: 1 de 1" in out.getvalue()
    task_dirs = [item for item in out_dir.iterdir() if item.is_dir()]
    assert len(task_dirs) == 1
    task_dir = task_dirs[0]
    spec = json.loads((task_dir / "task.json").read_text(encoding="utf-8"))
    assert spec["id"].startswith("sample-repo-")
    assert spec["category"] == "bugfix"
    assert spec["hidden_tests"] == ["tests/test_calc.py"]

    solution = task_dir / "solution.patch"
    tests_patch = task_dir / "hidden_tests.patch"
    assert b"tests/" not in solution.read_bytes()
    assert b"src/" not in tests_patch.read_bytes()

    _git(repo, "checkout", "-q", spec["source"]["parent"])
    _git(repo, "apply", "--check", str(solution))
    _git(repo, "apply", "--check", str(tests_patch))
