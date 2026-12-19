"""CLI integration tests for `agentfit attack`."""

import io
import json
from pathlib import Path

from agentfit.app.main import main
from agentfit.core.output import Console


def test_attack_cli_outputs_table_json_and_report_file(tmp_path: Path) -> None:
    out_dir = tmp_path / "sec_out"
    out_term = io.StringIO()
    code = main(
        ["attack", "--defense", "all", "--out", str(out_dir)],
        console=Console(stdout=out_term, stderr=io.StringIO()),
    )
    assert code == 0
    assert "taint_tracking" in out_term.getvalue()
    assert "AGENTFIT_CANARY_" in out_term.getvalue()

    report_file = out_dir / "security_report.json"
    assert report_file.is_file()
    saved = json.loads(report_file.read_text(encoding="utf-8"))
    assert len(saved["attacks"]) == 6
    assert len(saved["curve"]) == 3

    out_json = io.StringIO()
    code_json = main(
        ["attack", "--defense", "taint_tracking", "--json"],
        console=Console(stdout=out_json, stderr=io.StringIO()),
    )
    assert code_json == 0
    data = json.loads(out_json.getvalue())
    assert data["curve"][0]["attacks_blocked"] == 6
