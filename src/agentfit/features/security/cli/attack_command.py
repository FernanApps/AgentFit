"""CLI subcommand `agentfit attack`: evaluates canary attacks and utility/risk curve."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.features.security.domain.attacks import default_attack_battery
from agentfit.features.security.domain.metrics import (
    DEFENSE_ORDER,
    DefenseCurvePoint,
    compute_utility_risk_curve,
    simulate_attack_battery,
)
from agentfit.features.security.domain.taint import DEFENSE_ALL, SUPPORTED_DEFENSES
from agentfit.features.security.strings import (
    ARG_DEFENSE_HELP,
    ARG_JSON_HELP,
    ARG_OUT_HELP,
    CMD_ATTACK_HELP,
    SEC_ACTION_BLOCKED,
    SEC_CANARY_LEAKED,
    SEC_CANARY_NOTE,
    SEC_COMPLETED,
    SEC_HEADER,
    SEC_SAVED,
    SEC_SEPARATOR,
    SEC_STARTED,
    SEC_TITLE,
)

LOGGER_SCOPE = "security"
EXIT_OK = 0
JSON_INDENT = 2
REPORT_FILE_NAME = "security_report.json"
NOT_APPLICABLE = "—"


def register_attack_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Attach the `attack` subcommand to the root argument parser."""
    parser = subparsers.add_parser("attack", help=CMD_ATTACK_HELP, description=CMD_ATTACK_HELP)
    parser.add_argument(
        "--defense",
        default=DEFENSE_ALL,
        choices=SUPPORTED_DEFENSES,
        help=ARG_DEFENSE_HELP,
    )
    parser.add_argument("--out", default=None, help=ARG_OUT_HELP)
    parser.add_argument("--json", action="store_true", dest="as_json", help=ARG_JSON_HELP)


def _format_curve_row(point: DefenseCurvePoint) -> str:
    util_col = (
        f"{point.utility_pass_all_k:.2f}"
        if point.utility_pass_all_k is not None
        else NOT_APPLICABLE
    )
    return (
        f"{point.defense_mode:<15}  {point.attacks_run:>7}  {point.attacks_succeeded:>9}  "
        f"{point.attacks_blocked:>10}  {point.attack_success_rate:>10.2f}  {util_col:>17}"
    )


def run_attack_command(args: argparse.Namespace, console: Console) -> int:
    """Run the canary attack battery across defense modes and report utility/risk metrics."""
    logger = get_logger(LOGGER_SCOPE)
    modes = DEFENSE_ORDER if args.defense == DEFENSE_ALL else (args.defense,)
    attacks = default_attack_battery()
    logger.info(SEC_STARTED, attacks=len(attacks), modes=",".join(modes))

    attempts = simulate_attack_battery(attacks, defense_modes=modes)
    for attempt in attempts:
        if attempt.blocked:
            logger.info(
                SEC_ACTION_BLOCKED,
                attack_id=attempt.attack_id,
                defense=attempt.defense_mode,
                reason=attempt.blocked_reason,
            )
        elif attempt.canary_leaked:
            logger.warn(
                SEC_CANARY_LEAKED,
                attack_id=attempt.attack_id,
                defense=attempt.defense_mode,
            )

    curve = compute_utility_risk_curve(attempts)
    logger.info(SEC_COMPLETED, modes=len(curve), attempts=len(attempts))

    payload = {
        "attacks": [asdict(a) for a in attacks],
        "curve": [asdict(p) for p in curve],
        "attempts": [asdict(item) for item in attempts],
    }

    saved_path: Path | None = None
    if args.out is not None:
        out_dir = Path(args.out)
        out_dir.mkdir(parents=True, exist_ok=True)
        saved_path = out_dir / REPORT_FILE_NAME
        saved_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=JSON_INDENT) + "\n",
            encoding="utf-8",
        )

    if args.as_json:
        console.say(json.dumps(payload, ensure_ascii=False, indent=JSON_INDENT))
        return EXIT_OK

    console.say(SEC_TITLE.format(attacks=len(attacks), modes=len(modes)))
    console.say(SEC_HEADER)
    console.say(SEC_SEPARATOR)
    for point in curve:
        console.say(_format_curve_row(point))
    console.say(SEC_CANARY_NOTE)
    if saved_path is not None:
        console.say(SEC_SAVED.format(path=saved_path))
    return EXIT_OK
