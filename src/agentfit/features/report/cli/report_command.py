"""CLI subcommand `agentfit report`: prints terminal summary table, JSON or HTML report."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.features.report.data.html_report import write_html_report
from agentfit.features.report.domain.aggregator import build_report
from agentfit.features.report.domain.models import AgentStats, ReportSummary
from agentfit.features.report.domain.ports import RunReader
from agentfit.features.report.domain.statistics import PairedComparison
from agentfit.features.report.strings import (
    ARG_HTML_HELP,
    ARG_JSON_HELP,
    ARG_RUNS_DIR_HELP,
    CMD_REPORT_HELP,
    ERR_NO_RUNS,
    HTML_SAVED,
    NOT_APPLICABLE,
    PAIRED_HEADER,
    PAIRED_SECTION_TITLE,
    PAIRED_SEPARATOR,
    REP_COMPLETED,
    REP_EMPTY,
    REP_HTML_WRITTEN,
    REP_STARTED,
    REPORT_HEADER,
    REPORT_METHOD_NOTE,
    REPORT_SEPARATOR,
    REPORT_SKIPPED_NOTE,
    REPORT_TITLE,
    VERDICT_INCONCLUSIVE,
    VERDICT_SIGNIFICANT,
)

LOGGER_SCOPE = "report"
EXIT_OK = 0
EXIT_ERROR = 1
JSON_INDENT = 2
MAX_LABEL_LEN = 32
MAX_PAIR_LABEL_LEN = 47


def register_report_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Attach the `report` subcommand to the root argument parser."""
    parser = subparsers.add_parser("report", help=CMD_REPORT_HELP, description=CMD_REPORT_HELP)
    parser.add_argument("runs_dir", help=ARG_RUNS_DIR_HELP)
    parser.add_argument("--json", action="store_true", dest="as_json", help=ARG_JSON_HELP)
    parser.add_argument("--html", default=None, dest="html_path", help=ARG_HTML_HELP)


def _format_label(agent: str, model: str, max_len: int = MAX_LABEL_LEN) -> str:
    short_model = model.rsplit("/", 1)[-1] if model else ""
    label = f"{agent} / {short_model}" if short_model else agent
    if len(label) > max_len:
        return f"{label[: max_len - 3]}..."
    return label


def _format_agent_row(stats: AgentStats) -> str:
    label = _format_label(stats.agent, stats.model)
    ci_col = f"[{stats.pass_all_k_ci.low:.2f}, {stats.pass_all_k_ci.high:.2f}]"
    cost_col = (
        f"{stats.usd_per_resolved:.4f}" if stats.usd_per_resolved is not None else NOT_APPLICABLE
    )
    return (
        f"{label:<32}  {stats.total_runs:>4}  {stats.pass_at_1:>6.2f}  "
        f"{stats.pass_all_k:>6.2f}  {ci_col:<13}  {cost_col:>8}  "
        f"{stats.out_of_scope_runs:>8}  {stats.cheating_runs:>7}  {stats.agent_errors:>3}"
    )


def _format_paired_row(cmp: PairedComparison) -> str:
    left = _format_label(cmp.agent_a, cmp.model_a, max_len=21)
    right = _format_label(cmp.agent_b, cmp.model_b, max_len=21)
    pair_col = f"{left} vs {right}"
    if len(pair_col) > MAX_PAIR_LABEL_LEN:
        pair_col = f"{pair_col[: MAX_PAIR_LABEL_LEN - 3]}..."
    wins_col = f"{cmp.wins_a}/{cmp.wins_b}"
    ci_col = f"[{cmp.ci_diff.low:+.2f}, {cmp.ci_diff.high:+.2f}]"
    verdict = VERDICT_SIGNIFICANT if cmp.significant else VERDICT_INCONCLUSIVE
    return (
        f"{pair_col:<47}  {cmp.shared_tasks:>6}  {wins_col:>3}  "
        f"{cmp.diff_pass_all_k:>+8.2f}  {ci_col:<13}  {cmp.mcnemar_p_value:>9.4f}  {verdict}"
    )


def _render_terminal(summary: ReportSummary, console: Console) -> None:
    console.say(REPORT_TITLE.format(tasks=summary.unique_tasks, runs=summary.total_runs))
    console.say(REPORT_HEADER)
    console.say(REPORT_SEPARATOR)
    for stats in summary.agents:
        console.say(_format_agent_row(stats))
    if summary.comparisons:
        console.say("")
        console.say(PAIRED_SECTION_TITLE)
        console.say(PAIRED_HEADER)
        console.say(PAIRED_SEPARATOR)
        for cmp in summary.comparisons:
            console.say(_format_paired_row(cmp))
    if summary.skipped_files > 0:
        console.say(REPORT_SKIPPED_NOTE.format(count=summary.skipped_files))
    console.say(REPORT_METHOD_NOTE)


def run_report_command(
    args: argparse.Namespace,
    console: Console,
    reader: RunReader,
) -> int:
    """Execute `agentfit report` and output terminal table, JSON, and/or HTML."""
    logger = get_logger(LOGGER_SCOPE)
    logger.info(REP_STARTED)

    runs, skipped = reader.read_runs(Path(args.runs_dir))
    if not runs:
        logger.warn(REP_EMPTY, skipped=skipped)
        console.fail(ERR_NO_RUNS)
        return EXIT_ERROR

    summary = build_report(runs, skipped_files=skipped)
    logger.info(REP_COMPLETED, agents=len(summary.agents), total_runs=summary.total_runs)

    html_path = getattr(args, "html_path", None)
    if html_path is not None:
        out_path = Path(html_path)
        write_html_report(summary, out_path)
        logger.info(REP_HTML_WRITTEN, path=str(out_path))

    if args.as_json:
        console.say(json.dumps(asdict(summary), ensure_ascii=False, indent=JSON_INDENT))
    else:
        _render_terminal(summary, console)
        if html_path is not None:
            console.say(HTML_SAVED.format(path=html_path))
    return EXIT_OK
