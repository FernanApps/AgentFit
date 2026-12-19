"""Application entry point: wires configuration, logging, and CLI commands."""

import argparse
from collections.abc import Sequence
from importlib.metadata import version
from pathlib import Path

from agentfit.app.strings import (
    APP_STARTED,
    CLI_DESCRIPTION,
    CONFIG_LOADED,
    INVALID_CONFIG_VALUE,
    PROG_NAME,
    VERSION_HELP,
    VERSION_TEMPLATE,
)
from agentfit.core.config import load_config
from agentfit.core.logging import configure_logging, get_logger
from agentfit.core.output import Console
from agentfit.features.adapters.data.factory import default_adapter_registry
from agentfit.features.adapters.domain.base import StackAdapter
from agentfit.features.adapters.domain.models import ADAPTER_AUTO, ADAPTER_PYTHON
from agentfit.features.adapters.domain.registry import AdapterRegistry
from agentfit.features.adapters.strings import (
    ADAPTER_DETECTED,
    ADAPTER_FALLBACK,
    ADAPTER_SELECTED,
)
from agentfit.features.detectors.cli.grade_command import (
    register_grade_subparser,
    run_grade_command,
)
from agentfit.features.detectors.data.audit_reader import FileAuditRunReader
from agentfit.features.detectors.domain.hacking_rules import DEFAULT_HACKING_MARKERS
from agentfit.features.execution.cli.doctor_command import (
    register_doctor_subparser,
    run_doctor_command,
)
from agentfit.features.execution.cli.run_command import (
    AGENT_ANTIGRAVITY,
    DEFAULT_AGENT,
    PROTOCOL_ACP,
    PROTOCOL_LEGACY,
    register_run_subparser,
    run_execute_command,
)
from agentfit.features.execution.data.acp_client import AcpAgentRunner
from agentfit.features.execution.data.antigravity_runner import AntigravityRunner
from agentfit.features.execution.data.docker_opencode import DockerOpenCodeRunner
from agentfit.features.execution.data.run_store import FileRunStore
from agentfit.features.execution.data.snapshot_workspace import GitSnapshotWorkspaceFactory
from agentfit.features.execution.domain.ports import AgentRunner
from agentfit.features.factory.cli.factory_command import (
    register_factory_subparser,
    run_factory_command,
)
from agentfit.features.harness.cli.optimize_command import (
    register_optimize_subparser,
    run_optimize_command,
)
from agentfit.features.harness.data.store import FileHarnessRunReader
from agentfit.features.mining.cli.command import register_mine_subparser, run_mine_command
from agentfit.features.mining.cli.validate_command import (
    register_validate_subparser,
    run_validate_command,
)
from agentfit.features.mining.data.git_history import GitCommitHistoryReader
from agentfit.features.mining.data.git_patches import GitPatchReader
from agentfit.features.mining.data.task_store import FileTaskWriter
from agentfit.features.report.cli.report_command import (
    register_report_subparser,
    run_report_command,
)
from agentfit.features.report.data.run_reader import FileRunReader
from agentfit.features.router.cli.route_command import (
    register_route_subparser,
    run_route_command,
)
from agentfit.features.router.data.profile_reader import FileProfileReader
from agentfit.features.security.cli.attack_command import (
    register_attack_subparser,
    run_attack_command,
)
from agentfit.shared.data.git_workspace import GitWorkspaceFactory
from agentfit.shared.data.task_store import FileTaskStore

PACKAGE_NAME = "agentfit"
LOGGER_SCOPE = "app"
ADAPTERS_LOGGER_SCOPE = "adapters"
EXIT_OK = 0


def _resolve_version() -> str:
    return version(PACKAGE_NAME)


def _resolve_adapter(
    registry: AdapterRegistry,
    adapter_name: str,
    repo_path: Path,
    default: str | None = None,
) -> StackAdapter | None:
    adapter_logger = get_logger(ADAPTERS_LOGGER_SCOPE)
    if adapter_name != ADAPTER_AUTO:
        selected = registry.get(adapter_name)
        adapter_logger.info(ADAPTER_SELECTED, adapter=selected.name)
        return selected
    detected = registry.detect(repo_path)
    if detected is not None:
        adapter_logger.info(ADAPTER_DETECTED, adapter=detected.name)
        return detected
    if default is not None:
        fallback = registry.get(default)
        adapter_logger.info(ADAPTER_FALLBACK, adapter=fallback.name)
        return fallback
    return None


def _select_agent_runner(agent: str, protocol: str, network_mode: str) -> AgentRunner:
    if protocol == PROTOCOL_ACP:
        return AcpAgentRunner(agent)
    if protocol == PROTOCOL_LEGACY:
        if agent == AGENT_ANTIGRAVITY:
            return AntigravityRunner()
        if agent == DEFAULT_AGENT:
            return DockerOpenCodeRunner(network_mode=network_mode)
        return AcpAgentRunner(agent)
    if agent == DEFAULT_AGENT:
        return DockerOpenCodeRunner(network_mode=network_mode)
    return AcpAgentRunner(agent)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog=PROG_NAME, description=CLI_DESCRIPTION)
    parser.add_argument(
        "--version",
        action="store_true",
        help=VERSION_HELP,
    )
    subparsers = parser.add_subparsers(dest="command")
    register_mine_subparser(subparsers)
    register_validate_subparser(subparsers)
    register_run_subparser(subparsers)
    register_grade_subparser(subparsers)
    register_report_subparser(subparsers)
    register_optimize_subparser(subparsers)
    register_attack_subparser(subparsers)
    register_route_subparser(subparsers)
    register_factory_subparser(subparsers)
    register_doctor_subparser(subparsers)
    return parser


def main(argv: Sequence[str] | None = None, console: Console | None = None) -> int:
    """Run the AgentFit CLI and return a process exit code."""
    load_result = load_config()
    configure_logging(min_level=load_result.config.log_level)

    logger = get_logger(LOGGER_SCOPE)
    for issue in load_result.issues:
        logger.warn(
            INVALID_CONFIG_VALUE,
            variable=issue.variable,
            received=issue.received,
        )
    logger.debug(
        CONFIG_LOADED,
        environment=load_result.config.environment,
        log_level=load_result.config.log_level.name,
    )
    logger.info(APP_STARTED)

    output = Console() if console is None else console
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.version:
        output.say(VERSION_TEMPLATE.format(prog=PROG_NAME, version=_resolve_version()))
        return EXIT_OK

    registry = default_adapter_registry()

    if args.command == "mine":
        adapter = _resolve_adapter(registry, args.adapter, Path(args.repo))
        return run_mine_command(
            args,
            reader=GitCommitHistoryReader(),
            console=output,
            patch_reader=GitPatchReader(),
            writer=FileTaskWriter(),
            test_patterns=None if adapter is None else adapter.test_file_patterns(),
            exclude_paths=None if adapter is None else adapter.exclude_patterns(),
        )

    if args.command == "validate":
        suite_adapter = _resolve_adapter(
            registry, args.adapter, Path(args.repo), default=ADAPTER_PYTHON
        )
        assert suite_adapter is not None
        return run_validate_command(
            args,
            console=output,
            store=FileTaskStore(),
            factory=GitWorkspaceFactory(),
            runner=suite_adapter,
        )

    if args.command == "run":
        suite_adapter = _resolve_adapter(
            registry, args.adapter, Path(args.repo), default=ADAPTER_PYTHON
        )
        assert suite_adapter is not None
        runner = _select_agent_runner(args.agent, args.protocol, args.network)
        return run_execute_command(
            args,
            console=output,
            task_store=FileTaskStore(),
            snapshot_factory=GitSnapshotWorkspaceFactory(),
            agent_runner=runner,
            suite_runner=suite_adapter,
            run_store=FileRunStore(),
        )

    if args.command == "grade":
        markers = (
            DEFAULT_HACKING_MARKERS
            if args.adapter == ADAPTER_AUTO
            else registry.get(args.adapter).hacking_patterns()
        )
        return run_grade_command(
            args,
            console=output,
            reader=FileAuditRunReader(),
            stack_markers=markers,
        )

    if args.command == "report":
        return run_report_command(
            args,
            console=output,
            reader=FileRunReader(),
        )

    if args.command == "optimize":
        return run_optimize_command(
            args,
            console=output,
            reader=FileHarnessRunReader(),
        )

    if args.command == "attack":
        return run_attack_command(args, console=output)

    if args.command == "route":
        return run_route_command(args, console=output, reader=FileProfileReader())

    if args.command == "factory":
        return run_factory_command(args, console=output)

    if args.command == "doctor":
        return run_doctor_command(console=output)

    output.say(parser.format_help().rstrip("\n"))
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
