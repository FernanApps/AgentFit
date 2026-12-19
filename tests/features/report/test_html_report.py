"""Unit tests for the single-file HTML report generator."""

from pathlib import Path

from agentfit.features.report.data.html_report import render_html_report, write_html_report
from agentfit.features.report.domain.aggregator import build_report
from agentfit.features.report.domain.models import RunSummaryItem


def test_renders_self_contained_html_with_svg_and_escapes_names(tmp_path: Path) -> None:
    runs = [
        RunSummaryItem("t1", "agent<script>", "m1", 1, "resolved", 0.1, 12.0, 5, 0, 0),
        RunSummaryItem("t1", "agent<script>", "m1", 2, "failed_tests", 0.1, 14.0, 6, 0, 0),
        RunSummaryItem("t1", "opencode", "deepseek", 1, "resolved", 0.02, 8.0, 3, 0, 0),
        RunSummaryItem("t1", "opencode", "deepseek", 2, "resolved", 0.02, 9.0, 4, 0, 0),
    ]
    summary = build_report(runs, skipped_files=1, bootstrap_iterations=200)
    html_text = render_html_report(summary)

    assert "<!DOCTYPE html>" in html_text
    assert "<svg " in html_text
    assert "agent&lt;script&gt;" in html_text
    assert "<script>" not in html_text
    assert "inconsistente" in html_text
    assert "Comparaciones pareadas" in html_text

    out_file = tmp_path / "nested" / "report.html"
    write_html_report(summary, out_file)
    assert out_file.is_file()
    assert "AgentFit" in out_file.read_text(encoding="utf-8")
