"""CLI subcommand `agentfit route`: recommends an agent/model for a task."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.features.router.data.profile_reader import ProfileReader
from agentfit.features.router.domain.router import (
    CATEGORY_GENERAL,
    PRIORITY_BALANCED,
    SUPPORTED_CATEGORIES,
    SUPPORTED_PRIORITIES,
    RankedCandidate,
    classify_task_category,
    recommend_agent,
)
from agentfit.features.router.strings import (
    ARG_CATEGORY_HELP,
    ARG_JSON_HELP,
    ARG_PRIORITY_HELP,
    ARG_RUNS_DIR_HELP,
    ARG_TASK_HELP,
    CMD_ROUTE_HELP,
    ERR_NO_PROFILES,
    NOT_APPLICABLE,
    ROUTE_HEADER,
    ROUTE_SEPARATOR,
    ROUTE_TITLE,
    ROUTE_WINNER,
    RTR_COMPLETED,
    RTR_EMPTY,
    RTR_STARTED,
)

LOGGER_SCOPE = "router"
EXIT_OK = 0
EXIT_ERROR = 1
JSON_INDENT = 2
MAX_LABEL_LEN = 32


def register_route_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Attach the `route` subcommand to the root argument parser."""
    parser = subparsers.add_parser("route", help=CMD_ROUTE_HELP, description=CMD_ROUTE_HELP)
    parser.add_argument("runs_dir", help=ARG_RUNS_DIR_HELP)
    parser.add_argument(
        "--priority",
        default=PRIORITY_BALANCED,
        choices=SUPPORTED_PRIORITIES,
        help=ARG_PRIORITY_HELP,
    )
    parser.add_argument(
        "--category",
        default=None,
        choices=SUPPORTED_CATEGORIES,
        help=ARG_CATEGORY_HELP,
    )
    parser.add_argument("--task", default=None, help=ARG_TASK_HELP)
    parser.add_argument("--json", action="store_true", dest="as_json", help=ARG_JSON_HELP)


def _format_label(agent: str, model: str) -> str:
    short_model = model.rsplit("/", 1)[-1] if model else ""
    label = f"{agent} / {short_model}" if short_model else agent
    if len(label) > MAX_LABEL_LEN:
        return f"{label[: MAX_LABEL_LEN - 3]}..."
    return label


def _format_row(item: RankedCandidate) -> str:
    p = item.profile
    label = _format_label(p.agent, p.model)
    cost = f"{p.usd_per_resolved:.4f}" if p.usd_per_resolved is not None else NOT_APPLICABLE
    return (
        f"{label:<32}  {p.pass_all_k:>6.2f}  {p.pass_at_1:>6.2f}  "
        f"{cost:>8}  {p.cheating_runs:>7}  {item.score:>7.3f}"
    )


def run_route_command(
    args: argparse.Namespace,
    console: Console,
    reader: ProfileReader,
) -> int:
    """Execute `agentfit route` and recommend the best agent/model pair."""
    logger = get_logger(LOGGER_SCOPE)
    category = args.category or (
        classify_task_category(args.task) if args.task else CATEGORY_GENERAL
    )
    logger.info(RTR_STARTED, priority=args.priority, category=category)

    profiles, skipped = reader.read_profiles(Path(args.runs_dir))
    decision = recommend_agent(profiles, priority=args.priority, category=category)
    if decision is None:
        logger.warn(RTR_EMPTY, skipped=skipped)
        console.fail(ERR_NO_PROFILES)
        return EXIT_ERROR

    winner = decision.recommended
    logger.info(
        RTR_COMPLETED,
        agent=winner.profile.agent,
        model=winner.profile.model,
        score=winner.score,
    )

    if args.as_json:
        console.say(json.dumps(asdict(decision), ensure_ascii=False, indent=JSON_INDENT))
        return EXIT_OK

    cost_str = (
        f"{winner.profile.usd_per_resolved:.4f}"
        if winner.profile.usd_per_resolved is not None
        else NOT_APPLICABLE
    )
    console.say(ROUTE_TITLE.format(priority=decision.priority, category=decision.category))
    console.say(
        ROUTE_WINNER.format(
            agent=winner.profile.agent,
            model=winner.profile.model,
            score=winner.score,
            pass_k=winner.profile.pass_all_k,
            cost=cost_str,
        )
    )
    console.say(ROUTE_HEADER)
    console.say(ROUTE_SEPARATOR)
    for candidate in decision.ranking:
        console.say(_format_row(candidate))
    return EXIT_OK
