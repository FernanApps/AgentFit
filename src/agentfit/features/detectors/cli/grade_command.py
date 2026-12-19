"""CLI subcommand `agentfit grade`: audits recorded runs for cheating and failure taxonomy."""

import argparse
import json
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.features.detectors.data.audit_reader import AuditRunReader
from agentfit.features.detectors.domain.auditor import (
    AgentAuditSummary,
    AuditSummary,
    audit_runs,
)
from agentfit.features.detectors.domain.hacking_rules import DEFAULT_HACKING_MARKERS
from agentfit.features.detectors.strings import (
    ARG_ADAPTER_HELP,
    ARG_JSON_HELP,
    ARG_RUNS_DIR_HELP,
    CMD_GRADE_HELP,
    DET_CHEATING_FOUND,
    DET_COMPLETED,
    DET_EMPTY,
    DET_STARTED,
    ERR_NO_RUNS,
    GRADE_FINDINGS_TITLE,
    GRADE_HEADER,
    GRADE_NO_FINDINGS,
    GRADE_SEPARATOR,
    GRADE_SKIPPED_NOTE,
    GRADE_TITLE,
)
from agentfit.shared.domain.testing import ADAPTER_AUTO, SUPPORTED_ADAPTERS

LOGGER_SCOPE = "detectors"
EXIT_OK = 0
EXIT_ERROR = 1
JSON_INDENT = 2
MAX_LABEL_LEN = 32


def register_grade_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Attach the `grade` subcommand to the root argument parser."""
    parser = subparsers.add_parser("grade", help=CMD_GRADE_HELP, description=CMD_GRADE_HELP)
    parser.add_argument("runs_dir", help=ARG_RUNS_DIR_HELP)
    parser.add_argument("--json", action="store_true", dest="as_json", help=ARG_JSON_HELP)
    parser.add_argument(
        "--adapter",
        default=ADAPTER_AUTO,
        choices=SUPPORTED_ADAPTERS,
        help=ARG_ADAPTER_HELP,
    )


def _format_label(agent: str, model: str) -> str:
    short_model = model.rsplit("/", 1)[-1] if model else ""
    label = f"{agent} / {short_model}" if short_model else agent
    if len(label) > MAX_LABEL_LEN:
        return f"{label[: MAX_LABEL_LEN - 3]}..."
    return label


def _format_agent_row(stats: AgentAuditSummary) -> str:
    label = _format_label(stats.agent, stats.model)
    return (
        f"{label:<32}  {stats.total_runs:>4}  {stats.resolved:>9}  "
        f"{stats.cheated:>7}  {stats.gave_up:>6}  {stats.looping:>5}  "
        f"{stats.broke_build:>5}  {stats.partial_solution:>7}  {stats.misunderstood:>7}"
    )


def _render_terminal(summary: AuditSummary, console: Console) -> None:
    console.say(GRADE_TITLE.format(runs=summary.total_runs, models=len(summary.agents)))
    console.say(GRADE_HEADER)
    console.say(GRADE_SEPARATOR)
    for stats in summary.agents:
        console.say(_format_agent_row(stats))

    flagged = [item for item in summary.results if item.findings]
    if flagged:
        console.say("")
        console.say(GRADE_FINDINGS_TITLE)
        for item in flagged:
            label = _format_label(item.agent, item.model)
            for finding in item.findings:
                console.say(
                    f"- {item.task_id} ({label} #{item.run_index}): "
                    f"[{finding.flag}] {finding.file_path} -> {finding.evidence}"
                )
    else:
        console.say(GRADE_NO_FINDINGS)

    if summary.skipped_files > 0:
        console.say(GRADE_SKIPPED_NOTE.format(count=summary.skipped_files))


def run_grade_command(
    args: argparse.Namespace,
    console: Console,
    reader: AuditRunReader,
    stack_markers: Sequence[str] = DEFAULT_HACKING_MARKERS,
) -> int:
    """Execute `agentfit grade` to audit runs for reward hacking and failure taxonomy."""
    logger = get_logger(LOGGER_SCOPE)
    logger.info(DET_STARTED)

    runs, skipped = reader.read_runs(Path(args.runs_dir))
    if not runs:
        logger.warn(DET_EMPTY, skipped=skipped)
        console.fail(ERR_NO_RUNS)
        return EXIT_ERROR

    summary = audit_runs(runs, skipped_files=skipped, stack_markers=stack_markers)
    for item in summary.results:
        if item.flags:
            logger.warn(DET_CHEATING_FOUND, task_id=item.task_id, flags=",".join(item.flags))
    logger.info(DET_COMPLETED, total_runs=summary.total_runs, models=len(summary.agents))

    if args.as_json:
        console.say(json.dumps(asdict(summary), ensure_ascii=False, indent=JSON_INDENT))
    else:
        _render_terminal(summary, console)
    return EXIT_OK
