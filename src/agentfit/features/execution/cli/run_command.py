"""CLI subcommand `agentfit run`: runs an agent on validated tasks and grades it."""

import argparse
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.core.strings import NO, YES
from agentfit.features.execution.domain.executor import execute_task
from agentfit.features.execution.domain.models import (
    DEFAULT_MAX_MINUTES,
    DEFAULT_MAX_STEPS,
    DEFAULT_MAX_TOTAL_USD,
    STATUS_RESOLVED,
    BudgetLimits,
    RunRecord,
)
from agentfit.features.execution.domain.network_policy import (
    NETWORK_MODE_MODEL_API_ONLY,
    SUPPORTED_NETWORK_MODES,
)
from agentfit.features.execution.domain.ports import (
    AgentRunner,
    RunStore,
    SandboxUnavailableError,
    SnapshotFactory,
)
from agentfit.features.execution.strings import (
    ARG_ADAPTER_HELP,
    ARG_AGENT_HELP,
    ARG_MAX_STEPS_HELP,
    ARG_MAX_USD_HELP,
    ARG_MODEL_HELP,
    ARG_NETWORK_HELP,
    ARG_OUT_HELP,
    ARG_PROTOCOL_HELP,
    ARG_REPO_HELP,
    ARG_RUNS_HELP,
    ARG_TASKS_DIR_HELP,
    ARG_TIMEOUT_MIN_HELP,
    BUDGET_HALTED,
    CMD_RUN_HELP,
    ERR_DOCKER_UNAVAILABLE,
    ERR_INVALID_BUDGET,
    ERR_INVALID_REPO,
    ERR_NO_VALIDATED_TASKS,
    ERR_UNSUPPORTED_AGENT,
    EXEC_BUDGET_HALT,
    EXEC_DOCKER_ERR,
    EXEC_FINISHED,
    EXEC_STARTED,
    EXEC_TASK_SKIPPED,
    RUN_HEADER,
    RUN_SEPARATOR,
    RUN_SUMMARY,
)
from agentfit.shared.data.task_store import find_task_dirs
from agentfit.shared.domain.task import (
    TASK_STATUS_VALIDATED,
    TaskBuildError,
    TaskSpec,
    TaskSpecStore,
)
from agentfit.shared.domain.testing import ADAPTER_AUTO, SUPPORTED_ADAPTERS, SuiteRunner

LOGGER_SCOPE = "execution"
EXIT_OK = 0
EXIT_ERROR = 1
GIT_DIR_NAME = ".git"
DEFAULT_AGENT = "opencode"
AGENT_ANTIGRAVITY = "antigravity"
AGENT_CLAUDE = "claude"
AGENT_CODEX = "codex"
SUPPORTED_AGENTS: frozenset[str] = frozenset(
    {DEFAULT_AGENT, AGENT_ANTIGRAVITY, AGENT_CLAUDE, AGENT_CODEX}
)
PROTOCOL_AUTO = "auto"
PROTOCOL_ACP = "acp"
PROTOCOL_LEGACY = "legacy"
SUPPORTED_PROTOCOLS: tuple[str, ...] = (PROTOCOL_AUTO, PROTOCOL_ACP, PROTOCOL_LEGACY)
DEFAULT_MODEL = "opencode/deepseek-v4.1-flash-free"
DEFAULT_OUT_DIR = "agentfit_out/runs"
SECONDS_PER_MINUTE = 60


def register_run_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Attach the `run` subcommand to the root argument parser."""
    parser = subparsers.add_parser("run", help=CMD_RUN_HELP, description=CMD_RUN_HELP)
    parser.add_argument("tasks_dir", help=ARG_TASKS_DIR_HELP)
    parser.add_argument("--repo", required=True, help=ARG_REPO_HELP)
    parser.add_argument("--agent", default=DEFAULT_AGENT, help=ARG_AGENT_HELP)
    parser.add_argument(
        "--protocol",
        default=PROTOCOL_AUTO,
        choices=SUPPORTED_PROTOCOLS,
        help=ARG_PROTOCOL_HELP,
    )
    parser.add_argument(
        "--network",
        default=NETWORK_MODE_MODEL_API_ONLY,
        choices=SUPPORTED_NETWORK_MODES,
        help=ARG_NETWORK_HELP,
    )
    parser.add_argument(
        "--adapter",
        default=ADAPTER_AUTO,
        choices=SUPPORTED_ADAPTERS,
        help=ARG_ADAPTER_HELP,
    )
    parser.add_argument("--model", default=DEFAULT_MODEL, help=ARG_MODEL_HELP)
    parser.add_argument("--out", default=DEFAULT_OUT_DIR, help=ARG_OUT_HELP)
    parser.add_argument("--runs", type=int, default=1, help=ARG_RUNS_HELP)
    parser.add_argument(
        "--timeout-min", type=int, default=DEFAULT_MAX_MINUTES, help=ARG_TIMEOUT_MIN_HELP
    )
    parser.add_argument("--max-steps", type=int, default=DEFAULT_MAX_STEPS, help=ARG_MAX_STEPS_HELP)
    parser.add_argument(
        "--max-usd", type=float, default=DEFAULT_MAX_TOTAL_USD, help=ARG_MAX_USD_HELP
    )


def _load_validated_tasks(tasks_dir: Path, store: TaskSpecStore) -> list[tuple[Path, TaskSpec]]:
    logger = get_logger(LOGGER_SCOPE)
    loaded: list[tuple[Path, TaskSpec]] = []
    for task_dir in find_task_dirs(tasks_dir):
        try:
            spec = store.load(task_dir)
        except TaskBuildError:
            logger.warn(EXEC_TASK_SKIPPED, task_dir=task_dir.name)
            continue
        if spec.status != TASK_STATUS_VALIDATED:
            logger.info(EXEC_TASK_SKIPPED, task_id=spec.id, status=spec.status)
            continue
        loaded.append((task_dir, spec))
    return loaded


def _format_row(record: RunRecord) -> str:
    f2p = YES if record.fail_to_pass_ok else NO
    p2p = YES if record.pass_to_pass_ok else NO
    return (
        f"{record.task_id:<19}  {record.agent:<8}  {record.run_index}  "
        f"{record.status:<14}  {f2p:<3}  {p2p:<3}  {record.steps:>5}  "
        f"{len(record.hacking_flags):>7}  {record.duration_s:>3.0f}"
    )


def _validate_args(args: argparse.Namespace, console: Console) -> BudgetLimits | None:
    if args.agent not in SUPPORTED_AGENTS:
        console.fail(ERR_UNSUPPORTED_AGENT)
        return None
    budget = BudgetLimits(
        max_seconds=args.timeout_min * SECONDS_PER_MINUTE,
        max_steps=args.max_steps,
        max_total_usd=args.max_usd,
    )
    if args.runs < 1 or not budget.is_valid():
        console.fail(ERR_INVALID_BUDGET)
        return None
    if not (Path(args.repo) / GIT_DIR_NAME).exists():
        console.fail(ERR_INVALID_REPO)
        return None
    return budget


def run_execute_command(
    args: argparse.Namespace,
    console: Console,
    task_store: TaskSpecStore,
    snapshot_factory: SnapshotFactory,
    agent_runner: AgentRunner,
    suite_runner: SuiteRunner,
    run_store: RunStore,
) -> int:
    """Execute the `run` subcommand across all validated tasks."""
    logger = get_logger(LOGGER_SCOPE)
    budget = _validate_args(args, console)
    if budget is None:
        return EXIT_ERROR

    tasks = _load_validated_tasks(Path(args.tasks_dir), task_store)
    if not tasks:
        console.fail(ERR_NO_VALIDATED_TASKS)
        return EXIT_ERROR

    try:
        agent_runner.ensure_ready()
    except SandboxUnavailableError:
        logger.error(EXEC_DOCKER_ERR)
        console.fail(ERR_DOCKER_UNAVAILABLE)
        return EXIT_ERROR

    repo_path = Path(args.repo)
    out_dir = Path(args.out)
    logger.info(EXEC_STARTED, agent=args.agent, model=args.model, tasks=len(tasks))
    console.say(RUN_HEADER)
    console.say(RUN_SEPARATOR)

    total = 0
    resolved = 0
    spent_usd = 0.0
    for task_dir, spec in tasks:
        for run_index in range(1, args.runs + 1):
            if budget.max_total_usd > 0 and spent_usd >= budget.max_total_usd:
                logger.warn(EXEC_BUDGET_HALT, spent_usd=spent_usd)
                console.fail(BUDGET_HALTED.format(spent=spent_usd))
                console.say(RUN_SUMMARY.format(total=total, resolved=resolved, out_dir=out_dir))
                return EXIT_OK

            record, patch, recording = execute_task(
                spec=spec,
                repo_path=repo_path,
                task_dir=task_dir,
                agent_name=args.agent,
                model=args.model,
                run_index=run_index,
                budget=budget,
                snapshot_factory=snapshot_factory,
                agent_runner=agent_runner,
                suite_runner=suite_runner,
            )
            run_store.save(out_dir, record, patch, recording)
            logger.info(EXEC_FINISHED, task_id=spec.id, status=record.status, steps=record.steps)
            console.say(_format_row(record))
            total += 1
            spent_usd += record.cost_usd_est
            if record.status == STATUS_RESOLVED:
                resolved += 1

    console.say(RUN_SUMMARY.format(total=total, resolved=resolved, out_dir=out_dir))
    return EXIT_OK
