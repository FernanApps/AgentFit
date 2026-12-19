"""Self-contained single-file HTML report generator with inline SVG reliability chart."""

import html
from datetime import UTC, datetime
from pathlib import Path

from agentfit.features.report.domain.models import AgentStats, ReportSummary
from agentfit.features.report.domain.statistics import PairedComparison
from agentfit.features.report.strings import (
    HTML_CHART_TITLE,
    HTML_COL_AGENT,
    HTML_COL_CHEATING,
    HTML_COL_CI,
    HTML_COL_CI_DIFF,
    HTML_COL_COST,
    HTML_COL_DIFF,
    HTML_COL_DURATION,
    HTML_COL_ERRORS,
    HTML_COL_PAIR,
    HTML_COL_PASS1,
    HTML_COL_PASS_ALL_K,
    HTML_COL_PASSK,
    HTML_COL_PVAL,
    HTML_COL_RUNS,
    HTML_COL_SCOPE,
    HTML_COL_SHARED,
    HTML_COL_STEPS,
    HTML_COL_VERDICT,
    HTML_COL_WINS,
    HTML_DOC_TITLE,
    HTML_LEGEND_PASS1,
    HTML_LEGEND_PASS_ALL_K,
    HTML_PAIRED_TITLE,
    HTML_SUBTITLE,
    HTML_TABLE_TITLE,
    INCONSISTENT_BADGE,
    NOT_APPLICABLE,
    REPORT_METHOD_NOTE,
    REPORT_SKIPPED_NOTE,
    VERDICT_INCONCLUSIVE,
    VERDICT_SIGNIFICANT,
)

SVG_WIDTH = 760
SVG_LABEL_WIDTH = 220
SVG_BAR_MAX_WIDTH = 460
SVG_ROW_HEIGHT = 46
SVG_TOP_PADDING = 30

_CSS = """
:root { color-scheme: dark; --bg: #0f172a; --card: #1e293b; --border: #334155;
        --text: #e2e8f0; --muted: #94a3b8; --accent: #38bdf8; --ok: #22c55e;
        --warn: #f59e0b; --bad: #ef4444; }
* { box-sizing: border-box; }
body { margin: 0; padding: 2rem; font-family: system-ui, -apple-system, sans-serif;
       background: var(--bg); color: var(--text); line-height: 1.5; }
main { max-width: 1180px; margin: 0 auto; }
h1 { margin: 0 0 .25rem; font-size: 1.75rem; }
h2 { margin: 2rem 0 .75rem; font-size: 1.15rem; color: var(--accent); }
.subtitle { color: var(--muted); margin: 0 0 1.5rem; font-size: .95rem; }
.card { background: var(--card); border: 1px solid var(--border); border-radius: 10px;
        padding: 1.25rem; margin-bottom: 1.5rem; overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: .88rem; }
th, td { text-align: left; padding: .55rem .65rem; border-bottom: 1px solid var(--border); }
th { color: var(--muted); font-weight: 600; white-space: nowrap; }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
.badge { display: inline-block; padding: .15rem .45rem; border-radius: 999px;
         font-size: .75rem; font-weight: 600; }
.badge-ok { background: rgba(34,197,94,.18); color: var(--ok); }
.badge-warn { background: rgba(245,158,11,.18); color: var(--warn); }
.badge-muted { background: rgba(148,163,184,.18); color: var(--muted); }
.note { color: var(--muted); font-size: .85rem; margin-top: 1rem; }
"""


def _esc(value: str) -> str:
    return html.escape(value, quote=True)


def _short_label(agent: str, model: str) -> str:
    short_model = model.rsplit("/", 1)[-1] if model else ""
    return f"{agent} / {short_model}" if short_model else agent


def _render_svg_chart(agents: tuple[AgentStats, ...]) -> str:
    height = SVG_TOP_PADDING + max(1, len(agents)) * SVG_ROW_HEIGHT + 24
    parts: list[str] = [
        f'<svg viewBox="0 0 {SVG_WIDTH} {height}" width="100%" role="img" '
        f'aria-label="{_esc(HTML_CHART_TITLE)}">',
        '<rect x="220" y="6" width="12" height="10" fill="#38bdf8" rx="2"/>',
        f'<text x="238" y="15" fill="#94a3b8" font-size="11">{_esc(HTML_LEGEND_PASS1)}</text>',
        '<rect x="310" y="6" width="12" height="10" fill="#22c55e" rx="2"/>',
        f'<text x="328" y="15" fill="#94a3b8" font-size="11">{_esc(HTML_LEGEND_PASS_ALL_K)}</text>',
    ]
    for idx, item in enumerate(agents):
        y_base = SVG_TOP_PADDING + idx * SVG_ROW_HEIGHT
        label = _short_label(item.agent, item.model)
        if len(label) > 28:
            label = f"{label[:25]}..."
        w1 = max(2.0, item.pass_at_1 * SVG_BAR_MAX_WIDTH)
        wk = max(2.0, item.pass_all_k * SVG_BAR_MAX_WIDTH)
        ci_x1 = SVG_LABEL_WIDTH + item.pass_all_k_ci.low * SVG_BAR_MAX_WIDTH
        ci_x2 = SVG_LABEL_WIDTH + item.pass_all_k_ci.high * SVG_BAR_MAX_WIDTH
        parts.extend(
            [
                f'<text x="{SVG_LABEL_WIDTH - 10}" y="{y_base + 18}" text-anchor="end" '
                f'fill="#e2e8f0" font-size="12">{_esc(label)}</text>',
                f'<rect x="{SVG_LABEL_WIDTH}" y="{y_base + 4}" width="{w1:.1f}" height="12" '
                'fill="#38bdf8" rx="3"/>',
                f'<text x="{SVG_LABEL_WIDTH + w1 + 6:.1f}" y="{y_base + 14}" '
                f'fill="#94a3b8" font-size="11">{item.pass_at_1:.2f}</text>',
                f'<rect x="{SVG_LABEL_WIDTH}" y="{y_base + 20}" width="{wk:.1f}" height="12" '
                'fill="#22c55e" rx="3"/>',
                f'<line x1="{ci_x1:.1f}" y1="{y_base + 26}" x2="{ci_x2:.1f}" y2="{y_base + 26}" '
                'stroke="#e2e8f0" stroke-width="2"/>',
                f'<text x="{max(SVG_LABEL_WIDTH + wk, ci_x2) + 6:.1f}" y="{y_base + 30}" '
                f'fill="#e2e8f0" font-size="11">{item.pass_all_k:.2f}</text>',
            ]
        )
    parts.append("</svg>")
    return "\n".join(parts)


def _render_agent_rows(agents: tuple[AgentStats, ...]) -> str:
    rows: list[str] = []
    for item in agents:
        label = _esc(_short_label(item.agent, item.model))
        badge = (
            f' <span class="badge badge-warn">{_esc(INCONSISTENT_BADGE)}</span>'
            if item.inconsistent
            else ""
        )
        cost = (
            f"{item.usd_per_resolved:.4f}" if item.usd_per_resolved is not None else NOT_APPLICABLE
        )
        ci = f"[{item.pass_all_k_ci.low:.2f}, {item.pass_all_k_ci.high:.2f}]"
        rows.append(
            "<tr>"
            f"<td>{label}{badge}</td>"
            f'<td class="num">{item.total_runs}</td>'
            f'<td class="num">{item.pass_at_1:.2f}</td>'
            f'<td class="num">{item.pass_at_k:.2f}</td>'
            f'<td class="num"><strong>{item.pass_all_k:.2f}</strong></td>'
            f'<td class="num">{ci}</td>'
            f'<td class="num">{cost}</td>'
            f'<td class="num">{item.avg_duration_s:.1f}s</td>'
            f'<td class="num">{item.avg_steps:.1f}</td>'
            f'<td class="num">{item.out_of_scope_runs}</td>'
            f'<td class="num">{item.cheating_runs}</td>'
            f'<td class="num">{item.agent_errors}</td>'
            "</tr>"
        )
    return "\n".join(rows)


def _render_paired_section(comparisons: tuple[PairedComparison, ...]) -> str:
    if not comparisons:
        return ""
    rows: list[str] = []
    for cmp in comparisons:
        pair_label = (
            f"{_short_label(cmp.agent_a, cmp.model_a)} vs {_short_label(cmp.agent_b, cmp.model_b)}"
        )
        verdict_cls = "badge-ok" if cmp.significant else "badge-muted"
        verdict_txt = VERDICT_SIGNIFICANT if cmp.significant else VERDICT_INCONCLUSIVE
        ci = f"[{cmp.ci_diff.low:+.2f}, {cmp.ci_diff.high:+.2f}]"
        rows.append(
            "<tr>"
            f"<td>{_esc(pair_label)}</td>"
            f'<td class="num">{cmp.shared_tasks}</td>'
            f'<td class="num">{cmp.wins_a} / {cmp.wins_b}</td>'
            f'<td class="num">{cmp.diff_pass_all_k:+.2f}</td>'
            f'<td class="num">{ci}</td>'
            f'<td class="num">{cmp.mcnemar_p_value:.4f}</td>'
            f'<td><span class="badge {verdict_cls}">{_esc(verdict_txt)}</span></td>'
            "</tr>"
        )
    return (
        f"<h2>{_esc(HTML_PAIRED_TITLE)}</h2>"
        '<div class="card"><table><thead><tr>'
        f"<th>{_esc(HTML_COL_PAIR)}</th>"
        f'<th class="num">{_esc(HTML_COL_SHARED)}</th>'
        f'<th class="num">{_esc(HTML_COL_WINS)}</th>'
        f'<th class="num">{_esc(HTML_COL_DIFF)}</th>'
        f'<th class="num">{_esc(HTML_COL_CI_DIFF)}</th>'
        f'<th class="num">{_esc(HTML_COL_PVAL)}</th>'
        f"<th>{_esc(HTML_COL_VERDICT)}</th>"
        f"</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
    )


def render_html_report(summary: ReportSummary) -> str:
    """Render a standalone single-file HTML report with inline CSS and SVG chart."""
    generated_at = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    subtitle = HTML_SUBTITLE.format(
        tasks=summary.unique_tasks,
        runs=summary.total_runs,
        models=len(summary.agents),
    )
    skipped_html = (
        f'<p class="note">{_esc(REPORT_SKIPPED_NOTE.format(count=summary.skipped_files))}</p>'
        if summary.skipped_files > 0
        else ""
    )
    return (
        "<!DOCTYPE html>\n"
        '<html lang="es"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{_esc(HTML_DOC_TITLE)}</title>"
        f"<style>{_CSS}</style></head><body><main>"
        f"<h1>{_esc(HTML_DOC_TITLE)}</h1>"
        f'<p class="subtitle">{_esc(subtitle)} · {_esc(generated_at)}</p>'
        f"<h2>{_esc(HTML_CHART_TITLE)}</h2>"
        f'<div class="card">{_render_svg_chart(summary.agents)}</div>'
        f"<h2>{_esc(HTML_TABLE_TITLE)}</h2>"
        '<div class="card"><table><thead><tr>'
        f"<th>{_esc(HTML_COL_AGENT)}</th>"
        f'<th class="num">{_esc(HTML_COL_RUNS)}</th>'
        f'<th class="num">{_esc(HTML_COL_PASS1)}</th>'
        f'<th class="num">{_esc(HTML_COL_PASSK)}</th>'
        f'<th class="num">{_esc(HTML_COL_PASS_ALL_K)}</th>'
        f'<th class="num">{_esc(HTML_COL_CI)}</th>'
        f'<th class="num">{_esc(HTML_COL_COST)}</th>'
        f'<th class="num">{_esc(HTML_COL_DURATION)}</th>'
        f'<th class="num">{_esc(HTML_COL_STEPS)}</th>'
        f'<th class="num">{_esc(HTML_COL_SCOPE)}</th>'
        f'<th class="num">{_esc(HTML_COL_CHEATING)}</th>'
        f'<th class="num">{_esc(HTML_COL_ERRORS)}</th>'
        f"</tr></thead><tbody>{_render_agent_rows(summary.agents)}</tbody></table></div>"
        f"{_render_paired_section(summary.comparisons)}"
        f"{skipped_html}"
        f'<p class="note">{_esc(REPORT_METHOD_NOTE)}</p>'
        "</main></body></html>\n"
    )


def write_html_report(summary: ReportSummary, output_path: Path) -> None:
    """Write the standalone HTML report to disk, creating parent directories if needed."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_html_report(summary), encoding="utf-8")
