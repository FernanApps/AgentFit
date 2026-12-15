"""CLI subcommand `agentfit report`: prints terminal summary table or JSON."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.features.report.domain.aggregator import build_report
from agentfit.features.report.domain.models import AgentStats, ReportSummary
from agentfit.features.report.domain.ports import RunReader
from agentfit.features.report.strings import (
    ARG_JSON_HELP,
    ARG_RUNS_DIR_HELP,
    CMD_REPORT_HELP,
    ERR_NO_RUNS,
    NOT_APPLICABLE,
    REP_COMPLETED,
    REP_EMPTY,
    REP_STARTED,
    REPORT_HEADER,
    REPORT_METHOD_NOTE,
    REPORT_SEPARATOR,
    REPORT_SKIPPED_NOTE,
    REPORT_TITLE,
)

LOGGER_SCOPE = "report"
EXIT_OK = 0
EXIT_ERROR = 1
JSON_INDENT = 2


def register_report_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Attach the `report` subcommand to the root argument parser."""
    parser = subparsers.add_parser("report", help=CMD_REPORT_HELP, description=CMD_REPORT_HELP)
    parser.add_argument("runs_dir", help=ARG_RUNS_DIR_HELP)
    parser.add_argument("--json", action="store_true", dest="as_json", help=ARG_JSON_HELP)


def _format_agent_row(stats: AgentStats) -> str:
    cost_col = (
        f"{stats.usd_per_resolved:.4f}" if stats.usd_per_resolved is not None else NOT_APPLICABLE
    )
    return (
        f"{stats.agent:<12}  {stats.total_runs:>8}  {stats.pass_at_1:>6.2f}  "
        f"{stats.pass_all_k:>6.2f}  {cost_col:>12}  {stats.out_of_scope_runs:>8}  "
        f"{stats.cheating_runs:>7}  {stats.agent_errors:>7}"
    )


def _render_terminal(summary: ReportSummary, console: Console) -> None:
    console.say(REPORT_TITLE.format(tasks=summary.unique_tasks, runs=summary.total_runs))
    console.say(REPORT_HEADER)
    console.say(REPORT_SEPARATOR)
    for stats in summary.agents:
        console.say(_format_agent_row(stats))
    if summary.skipped_files > 0:
        console.say(REPORT_SKIPPED_NOTE.format(count=summary.skipped_files))
    console.say(REPORT_METHOD_NOTE)


def run_report_command(
    args: argparse.Namespace,
    console: Console,
    reader: RunReader,
) -> int:
    """Execute `agentfit report` and output either a terminal table or JSON."""
    logger = get_logger(LOGGER_SCOPE)
    logger.info(REP_STARTED)

    runs, skipped = reader.read_runs(Path(args.runs_dir))
    if not runs:
        logger.warn(REP_EMPTY, skipped=skipped)
        console.fail(ERR_NO_RUNS)
        return EXIT_ERROR

    summary = build_report(runs, skipped_files=skipped)
    logger.info(REP_COMPLETED, agents=len(summary.agents), total_runs=summary.total_runs)

    if args.as_json:
        console.say(json.dumps(asdict(summary), ensure_ascii=False, indent=JSON_INDENT))
    else:
        _render_terminal(summary, console)
    return EXIT_OK
