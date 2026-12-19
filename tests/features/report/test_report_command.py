"""Integration tests for `agentfit report` reading run.json files from disk."""

import io
import json
from pathlib import Path

from agentfit.app.main import main
from agentfit.core.output import Console


def _write_run(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_report_reads_valid_runs_and_skips_malformed_files(tmp_path: Path) -> None:
    _write_run(
        tmp_path / "t1" / "opencode" / "1" / "run.json",
        {
            "task_id": "t1",
            "agent": "opencode",
            "model": "free",
            "run_index": 1,
            "status": "resolved",
            "cost_usd_est": 0.0,
            "duration_s": 12.5,
            "steps": 4,
            "out_of_scope_edits": [],
            "hacking_flags": [],
        },
    )
    # Malformed file (missing required fields) must be skipped, not crash.
    _write_run(tmp_path / "t2" / "opencode" / "1" / "run.json", {"task_id": "t2"})

    out = io.StringIO()
    err = io.StringIO()
    code = main(["report", str(tmp_path), "--json"], console=Console(stdout=out, stderr=err))

    assert code == 0
    assert err.getvalue() == ""
    data = json.loads(out.getvalue())
    assert data["total_runs"] == 1
    assert data["skipped_files"] == 1
    assert data["agents"][0]["agent"] == "opencode"
    assert data["agents"][0]["pass_at_1"] == 1.0


def test_report_terminal_output_and_empty_dir_error(tmp_path: Path) -> None:
    err = io.StringIO()
    empty_code = main(["report", str(tmp_path)], console=Console(stdout=io.StringIO(), stderr=err))
    assert empty_code == 1
    assert "no se encontraron resultados válidos" in err.getvalue()

    _write_run(
        tmp_path / "t1" / "opencode" / "1" / "run.json",
        {
            "task_id": "t1",
            "agent": "opencode",
            "model": "free",
            "run_index": 1,
            "status": "agent_error",
            "cost_usd_est": 0.0,
            "duration_s": 3.0,
            "steps": 0,
            "out_of_scope_edits": [],
            "hacking_flags": [],
        },
    )
    out = io.StringIO()
    ok_code = main(["report", str(tmp_path)], console=Console(stdout=out, stderr=io.StringIO()))
    assert ok_code == 0
    assert "opencode" in out.getvalue()
    assert "pass^k" in out.getvalue()


def test_report_writes_html_and_shows_paired_comparisons(tmp_path: Path) -> None:
    for agent, status in (("antigravity", "resolved"), ("opencode", "failed_tests")):
        _write_run(
            tmp_path / "t1" / agent / "1" / "run.json",
            {
                "task_id": "t1",
                "agent": agent,
                "model": "m1",
                "run_index": 1,
                "status": status,
                "cost_usd_est": 0.05,
                "duration_s": 10.0,
                "steps": 4,
                "out_of_scope_edits": [],
                "hacking_flags": [],
            },
        )

    html_out = tmp_path / "out" / "report.html"
    out = io.StringIO()
    code = main(
        ["report", str(tmp_path), "--html", str(html_out)],
        console=Console(stdout=out, stderr=io.StringIO()),
    )

    assert code == 0
    assert html_out.is_file()
    assert "Comparaciones pareadas" in out.getvalue()
    assert "Reporte HTML guardado en:" in out.getvalue()
