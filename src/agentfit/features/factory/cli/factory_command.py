"""CLI subcommand `agentfit factory`: manages halt switch and factory status."""

import argparse
import json
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.core.strings import NO, YES
from agentfit.features.factory.domain.halt import clear_halt, is_halted, request_halt
from agentfit.features.factory.strings import (
    ARG_AUTO_MERGE_HELP,
    ARG_HALT_HELP,
    ARG_JSON_HELP,
    ARG_REASON_HELP,
    ARG_RESUME_HELP,
    ARG_STATE_DIR_HELP,
    CMD_FACTORY_HELP,
    FAC_DEFAULT_HALT_REASON,
    FAC_HALT_CLEARED,
    FAC_HALT_SET,
    FAC_HALTED_MSG,
    FAC_NO_MERGE_NOTE,
    FAC_RESUMED_MSG,
    FAC_STATUS_ACTIVE,
    FAC_STATUS_CHECKED,
    FAC_STATUS_HALTED,
)

LOGGER_SCOPE = "factory"
EXIT_OK = 0
DEFAULT_STATE_DIR = "agentfit_out/factory"
JSON_INDENT = 2


def register_factory_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Attach the `factory` subcommand to the root argument parser."""
    parser = subparsers.add_parser("factory", help=CMD_FACTORY_HELP, description=CMD_FACTORY_HELP)
    parser.add_argument("--state-dir", default=DEFAULT_STATE_DIR, help=ARG_STATE_DIR_HELP)
    parser.add_argument("--halt", action="store_true", help=ARG_HALT_HELP)
    parser.add_argument("--resume", action="store_true", help=ARG_RESUME_HELP)
    parser.add_argument("--reason", default=FAC_DEFAULT_HALT_REASON, help=ARG_REASON_HELP)
    parser.add_argument(
        "--auto-merge", action="store_true", dest="auto_merge", help=ARG_AUTO_MERGE_HELP
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help=ARG_JSON_HELP)


def run_factory_command(args: argparse.Namespace, console: Console) -> int:
    """Execute `agentfit factory` to halt, resume, or inspect factory state."""
    logger = get_logger(LOGGER_SCOPE)
    state_dir = Path(args.state_dir)

    if args.halt:
        path = request_halt(state_dir, reason=args.reason)
        logger.info(FAC_HALT_SET, path=str(path))
        if args.as_json:
            console.say(json.dumps({"halted": True, "reason": args.reason}, ensure_ascii=False))
        else:
            console.say(FAC_HALTED_MSG.format(path=path))
        return EXIT_OK

    if args.resume:
        clear_halt(state_dir)
        logger.info(FAC_HALT_CLEARED)
        if args.as_json:
            console.say(json.dumps({"halted": False}, ensure_ascii=False))
        else:
            console.say(FAC_RESUMED_MSG)
        return EXIT_OK

    state = is_halted(state_dir)
    logger.info(FAC_STATUS_CHECKED, halted=state.halted, auto_merge=bool(args.auto_merge))
    if args.as_json:
        payload = {
            "halted": state.halted,
            "reason": state.reason,
            "timestamp": state.timestamp,
            "auto_merge": bool(args.auto_merge),
        }
        console.say(json.dumps(payload, ensure_ascii=False, indent=JSON_INDENT))
        return EXIT_OK

    if state.halted:
        console.say(FAC_STATUS_HALTED.format(reason=state.reason))
    else:
        flag = YES if args.auto_merge else NO
        console.say(FAC_STATUS_ACTIVE.format(auto_merge=flag))
        if not args.auto_merge:
            console.say(FAC_NO_MERGE_NOTE)
    return EXIT_OK
