"""Integration tests for `agentfit optimize` reading run.json and writing AGENTS.optimized.md."""

import io
import json
from pathlib import Path

from agentfit.app.main import main
from agentfit.core.output import Console


def _write_run(run_dir: Path, payload: object) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "run.json").write_text(json.dumps(payload), encoding="utf-8")


def test_optimize_writes_agents_md_and_report_json(tmp_path: Path) -> None:
    runs_dir = tmp_path / "runs"
    for idx in range(1, 5):
        _write_run(
            runs_dir / f"t{idx}" / "opencode" / "1",
            {
                "task_id": f"t{idx}",
                "agent": "opencode",
                "model": "deepseek",
                "run_index": 1,
                "status": "partial" if idx <= 3 else "resolved",
                "build_ok": True,
                "changed_files": ["src/a.py"],
                "hacking_flags": [],
            },
        )

    out_dir = tmp_path / "harness_out"
    out = io.StringIO()
    code = main(
        ["optimize", str(runs_dir), "--out", str(out_dir)],
        console=Console(stdout=out, stderr=io.StringIO()),
    )

    assert code == 0
    agents_file = out_dir / "AGENTS.optimized.md"
    report_file = out_dir / "optimization_report.json"
    assert agents_file.is_file()
    assert report_file.is_file()
    assert "boundary conditions" in agents_file.read_text(encoding="utf-8")

    report = json.loads(report_file.read_text(encoding="utf-8"))
    assert report["selected_variant"] == "fix_partial_solution"
    assert len(report["dev_tasks"]) + len(report["test_tasks"]) == 4
