"""CLI subcommand `agentfit validate`: marks each task valid or invalid."""

import argparse
from dataclasses import replace
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.features.mining.domain.ports import (
    SuiteRunner,
    TaskBuildError,
    TaskSpecStore,
    WorkspaceFactory,
)
from agentfit.features.mining.domain.task import (
    TASK_FILE,
    TASK_STATUS_INVALID,
    TASK_STATUS_VALIDATED,
    TaskSpec,
)
from agentfit.features.mining.domain.validation import (
    DEFAULT_RUNS,
    DEFAULT_TIMEOUT_SECONDS,
    MAX_RUNS,
    ValidationResult,
    validate_task,
)
from agentfit.features.mining.strings import (
    ARG_RUNS_HELP,
    ARG_TASKS_DIR_HELP,
    ARG_TIMEOUT_HELP,
    ARG_VALIDATE_REPO_HELP,
    CMD_VALIDATE_HELP,
    ERR_INVALID_REPO,
    ERR_INVALID_VALIDATE_ARGS,
    ERR_NO_TASKS,
    REASON_TEXTS,
    VALIDATE_HEADER,
    VALIDATE_SEPARATOR,
    VALIDATE_SUMMARY,
    VALIDATE_TASK_INVALID,
    VALIDATE_TASK_UNREADABLE,
    VALIDATE_TASK_VALID,
)

LOGGER_SCOPE = "validation"
EXIT_OK = 0
EXIT_ERROR = 1
GIT_DIR_NAME = ".git"
ID_COLUMN_WIDTH = 27
STATUS_COLUMN_WIDTH = 8


def register_validate_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    parser = subparsers.add_parser(
        "validate", help=CMD_VALIDATE_HELP, description=CMD_VALIDATE_HELP
    )
    parser.add_argument("tasks_dir", help=ARG_TASKS_DIR_HELP)
    parser.add_argument("--repo", required=True, help=ARG_VALIDATE_REPO_HELP)
    parser.add_argument("--runs", type=int, default=DEFAULT_RUNS, help=ARG_RUNS_HELP)
    parser.add_argument(
        "--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS, help=ARG_TIMEOUT_HELP
    )


def find_task_dirs(root: Path) -> list[Path]:
    """Return `root` itself or its direct subfolders that contain a task.json."""
    if (root / TASK_FILE).is_file():
        return [root]
    if not root.is_dir():
        return []
    return sorted(child for child in root.iterdir() if (child / TASK_FILE).is_file())


def _apply_result(spec: TaskSpec, result: ValidationResult) -> TaskSpec:
    if result.valid:
        return replace(
            spec,
            status=TASK_STATUS_VALIDATED,
            fail_to_pass=result.fail_to_pass,
            pass_to_pass=result.pass_to_pass,
            invalid_reason=None,
        )
    return replace(spec, status=TASK_STATUS_INVALID, invalid_reason=result.reason)


def _format_row(spec: TaskSpec) -> str:
    reason = REASON_TEXTS.get(spec.invalid_reason or "", spec.invalid_reason or "")
    return (
        f"{spec.id:<{ID_COLUMN_WIDTH}}  {spec.status:<{STATUS_COLUMN_WIDTH}}  "
        f"{len(spec.fail_to_pass):>3}  {len(spec.pass_to_pass):>3}  {reason}"
    ).rstrip()


def run_validate_command(
    args: argparse.Namespace,
    console: Console,
    store: TaskSpecStore,
    factory: WorkspaceFactory,
    runner: SuiteRunner,
) -> int:
    logger = get_logger(LOGGER_SCOPE)
    if not 1 <= args.runs <= MAX_RUNS or args.timeout < 1:
        console.fail(ERR_INVALID_VALIDATE_ARGS)
        return EXIT_ERROR
    repo_path = Path(args.repo)
    if not (repo_path / GIT_DIR_NAME).exists():
        console.fail(ERR_INVALID_REPO)
        return EXIT_ERROR
    task_dirs = find_task_dirs(Path(args.tasks_dir))
    if not task_dirs:
        console.fail(ERR_NO_TASKS)
        return EXIT_ERROR

    console.say(VALIDATE_HEADER)
    console.say(VALIDATE_SEPARATOR)
    valid_count = 0
    for task_dir in task_dirs:
        try:
            spec = store.load(task_dir)
        except TaskBuildError:
            logger.warn(VALIDATE_TASK_UNREADABLE, task_dir=task_dir.name)
            continue
        result = validate_task(spec, repo_path, task_dir, factory, runner, args.runs, args.timeout)
        updated = _apply_result(spec, result)
        store.save(task_dir, updated)
        message = VALIDATE_TASK_VALID if result.valid else VALIDATE_TASK_INVALID
        logger.info(message, task_id=spec.id, reason=result.reason)
        valid_count += 1 if result.valid else 0
        console.say(_format_row(updated))

    console.say(VALIDATE_SUMMARY.format(valid=valid_count, total=len(task_dirs)))
    return EXIT_OK
