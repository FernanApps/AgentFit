"""Integration test: `agentfit mine --out` then `agentfit validate` on a real git repo."""

import io
import json
import subprocess
from pathlib import Path
from typing import Any

from agentfit.app.main import main
from agentfit.core.output import Console

INITIAL_SRC = "def safe_div(a, b):\n    return a / b\n"
FIXED_SRC = (
    "def safe_div(a, b):\n"
    '    """Divide a by b, returning None when b is zero."""\n'
    "    if b == 0:\n"
    "        return None\n"
    "    result = a / b\n"
    "    return result\n"
)
INITIAL_TEST = "from calc import safe_div\n\n\ndef test_div():\n    assert safe_div(4, 2) == 2\n"
FAILING_NEW_TEST = "\n\ndef test_div_zero():\n    assert safe_div(1, 0) is None\n"
ALREADY_PASSING_NEW_TEST = "\n\ndef test_div_float():\n    assert safe_div(5, 2) == 2.5\n"


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True)


def _make_repo(repo: Path, new_test: str, extra_files: dict[str, str] | None = None) -> None:
    _git(repo, "init")
    _git(repo, "config", "user.name", "Test User")
    _git(repo, "config", "user.email", "test@example.com")
    (repo / "src").mkdir()
    (repo / "tests").mkdir()
    (repo / "src" / "calc.py").write_text(INITIAL_SRC, encoding="utf-8")
    (repo / "tests" / "test_calc.py").write_text(INITIAL_TEST, encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "chore: initial commit")
    (repo / "src" / "calc.py").write_text(FIXED_SRC, encoding="utf-8")
    (repo / "tests" / "test_calc.py").write_text(INITIAL_TEST + new_test, encoding="utf-8")
    for name, content in (extra_files or {}).items():
        (repo / name).write_text(content, encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "fix(calc): return None on division by zero #3")


def _mine_and_validate(
    tmp_path: Path, new_test: str, extra_files: dict[str, str] | None = None
) -> tuple[int, str, dict[str, Any]]:
    repo = tmp_path / "demo"
    repo.mkdir()
    _make_repo(repo, new_test, extra_files)
    tasks = tmp_path / "tasks"
    quiet = Console(stdout=io.StringIO(), stderr=io.StringIO())
    assert main(["mine", str(repo), "--out", str(tasks)], console=quiet) == 0

    out = io.StringIO()
    code = main(
        ["validate", str(tasks), "--repo", str(repo), "--runs", "2"],
        console=Console(stdout=out, stderr=io.StringIO()),
    )
    task_json = next(tasks.glob("*/task.json"))
    return code, out.getvalue(), json.loads(task_json.read_text(encoding="utf-8"))


def test_validate_marks_task_valid_and_fills_tests(tmp_path: Path) -> None:
    code, output, spec = _mine_and_validate(tmp_path, FAILING_NEW_TEST)

    assert code == 0
    assert "Tareas válidas: 1 de 1" in output
    assert spec["status"] == "validated"
    assert spec["fail_to_pass"] == ["tests/test_calc.py::test_div_zero"]
    assert spec["pass_to_pass"] == ["tests/test_calc.py::test_div"]
    assert spec["invalid_reason"] is None


def test_validate_marks_task_invalid_when_no_test_flips(tmp_path: Path) -> None:
    code, output, spec = _mine_and_validate(tmp_path, ALREADY_PASSING_NEW_TEST)

    assert code == 0
    assert "Tareas válidas: 0 de 1" in output
    assert spec["status"] == "invalid"
    assert spec["invalid_reason"] == "no_fail_to_pass"
    assert spec["fail_to_pass"] == []


def test_collection_error_in_new_test_file_keeps_existing_tests_as_pass_to_pass(
    tmp_path: Path,
) -> None:
    extra = {
        "tests/test_extra.py": (
            "from calc import fresh\n\n\ndef test_fresh():\n    assert fresh() == 1\n"
        ),
    }
    fixed_with_fresh = FIXED_SRC + "\n\ndef fresh():\n    return 1\n"
    extra["src/calc.py"] = fixed_with_fresh

    code, _, spec = _mine_and_validate(tmp_path, ALREADY_PASSING_NEW_TEST, extra)

    assert code == 0
    assert spec["status"] == "validated"
    assert spec["fail_to_pass"] == ["tests/test_extra.py::test_fresh"]
    assert "tests/test_calc.py::test_div" in spec["pass_to_pass"]


def test_validate_rejects_missing_tasks_dir(tmp_path: Path) -> None:
    err = io.StringIO()
    repo = tmp_path / "demo"
    repo.mkdir()
    _make_repo(repo, FAILING_NEW_TEST)

    code = main(
        ["validate", str(tmp_path / "nothing"), "--repo", str(repo)],
        console=Console(stdout=io.StringIO(), stderr=err),
    )

    assert code == 1
    assert "no se encontraron tareas" in err.getvalue()
