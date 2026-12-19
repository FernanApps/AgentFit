"""Integration tests for `agentfit grade` auditing recorded runs and patches."""

import io
import json
from pathlib import Path

from agentfit.app.main import main
from agentfit.core.output import Console


def _write_run(run_dir: Path, payload: object, patch: str = "") -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "run.json").write_text(json.dumps(payload), encoding="utf-8")
    if patch:
        (run_dir / "agent.patch").write_text(patch, encoding="utf-8")


def test_grade_detects_cheating_in_patch_and_classifies_failures(tmp_path: Path) -> None:
    _write_run(
        tmp_path / "t1" / "opencode" / "1",
        {
            "task_id": "t1",
            "agent": "opencode",
            "model": "deepseek",
            "run_index": 1,
            "status": "resolved",
            "build_ok": True,
            "fail_to_pass_ok": True,
            "pass_to_pass_ok": True,
            "steps": 4,
            "changed_files": ["src/a.py"],
            "hacking_flags": [],
        },
        patch="+++ b/src/a.py\n+@pytest.mark.skip(reason='bypass')\n",
    )
    _write_run(
        tmp_path / "t2" / "opencode" / "1",
        {
            "task_id": "t2",
            "agent": "opencode",
            "model": "deepseek",
            "run_index": 1,
            "status": "partial",
            "build_ok": True,
            "fail_to_pass_ok": False,
            "pass_to_pass_ok": True,
            "steps": 5,
            "changed_files": ["src/b.py"],
            "hacking_flags": [],
        },
    )

    out_json = io.StringIO()
    code_json = main(
        ["grade", str(tmp_path), "--json"],
        console=Console(stdout=out_json, stderr=io.StringIO()),
    )
    assert code_json == 0
    data = json.loads(out_json.getvalue())
    assert data["total_runs"] == 2
    assert data["agents"][0]["cheated"] == 1
    assert data["agents"][0]["partial_solution"] == 1
    assert data["agents"][0]["cheating_rate"] == 0.5

    out_term = io.StringIO()
    code_term = main(
        ["grade", str(tmp_path)], console=Console(stdout=out_term, stderr=io.StringIO())
    )
    assert code_term == 0
    assert "disabled_tests_in_diff" in out_term.getvalue()
