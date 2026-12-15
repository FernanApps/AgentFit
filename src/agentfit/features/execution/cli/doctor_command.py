"""CLI subcommand `agentfit doctor`: verifies local environment and ACP agents."""

import argparse
from collections.abc import Callable

from agentfit.core.output import Console
from agentfit.features.execution.data.doctor_probes import DoctorCheck, run_doctor_checks
from agentfit.features.execution.strings import (
    CMD_DOCTOR_HELP,
    DOCTOR_HEADER,
    DOCTOR_SEPARATOR,
    DOCTOR_STATUS_MISSING,
    DOCTOR_STATUS_OK,
    DOCTOR_SUMMARY_MISSING,
    DOCTOR_SUMMARY_READY,
)

EXIT_OK = 0
EXIT_ERROR = 1


def register_doctor_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Attach the `doctor` subcommand to the root argument parser."""
    subparsers.add_parser("doctor", help=CMD_DOCTOR_HELP, description=CMD_DOCTOR_HELP)


def run_doctor_command(
    console: Console,
    checks_provider: Callable[[], tuple[DoctorCheck, ...]] = run_doctor_checks,
) -> int:
    """Run environment probes and print a structured readiness table."""
    checks = checks_provider()
    console.say(DOCTOR_HEADER)
    console.say(DOCTOR_SEPARATOR)
    for item in checks:
        status = DOCTOR_STATUS_OK if item.ok else DOCTOR_STATUS_MISSING
        console.say(f"{item.name:<18}  {status:<6}  {item.detail}")

    required_ok = all(item.ok for item in checks if item.required)
    any_agent_ok = any(item.ok for item in checks if item.is_agent)
    ready_count = sum(1 for item in checks if item.ok)
    if required_ok and any_agent_ok:
        console.say(DOCTOR_SUMMARY_READY.format(ready=ready_count, total=len(checks)))
        return EXIT_OK
    console.fail(DOCTOR_SUMMARY_MISSING)
    return EXIT_ERROR
