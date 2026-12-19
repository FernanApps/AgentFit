"""CLI subcommand registration and formatting for `agentfit mine`."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.core.strings import NO, YES
from agentfit.features.mining.domain.filters import select_candidates
from agentfit.features.mining.domain.models import (
    DEFAULT_EXCLUDE_PATHS,
    DEFAULT_MAX_SRC_LINES,
    DEFAULT_MAX_TASKS,
    DEFAULT_MIN_SRC_LINES,
    DEFAULT_TEST_PATTERNS,
    CandidateCommit,
    MiningCriteria,
)
from agentfit.features.mining.domain.ports import (
    CommitHistoryReader,
    HistoryReadError,
    InvalidRepositoryError,
    PatchReader,
    TaskBuildError,
    TaskWriter,
)
from agentfit.features.mining.domain.task import BuiltTask
from agentfit.features.mining.domain.task_builder import build_task
from agentfit.features.mining.strings import (
    ARG_ADAPTER_HELP,
    ARG_JSON_HELP,
    ARG_MAX_LINES_HELP,
    ARG_MAX_TASKS_HELP,
    ARG_MIN_LINES_HELP,
    ARG_OUT_HELP,
    ARG_REPO_HELP,
    ARG_REVIEW_DESC_HELP,
    ARG_SINCE_HELP,
    CMD_MINE_HELP,
    EMPTY_RESULTS,
    ERR_GIT_FAILED,
    ERR_INVALID_CRITERIA,
    ERR_INVALID_REPO,
    HEADER_SUMMARY,
    MINE_COMPLETED,
    MINE_D_COMMITS_READ,
    MINE_DESC_SANITIZED,
    MINE_GIT_FAILED,
    MINE_INVALID_CRITERIA,
    MINE_INVALID_REPO,
    MINE_STARTED,
    MINE_TASK_SAVED,
    MINE_TASK_SKIPPED,
    REVIEW_HEADER,
    REVIEW_SEPARATOR,
    TABLE_HEADER,
    TABLE_SEPARATOR,
    TASKS_SAVED,
)
from agentfit.shared.domain.testing import ADAPTER_AUTO, SUPPORTED_ADAPTERS

LOGGER_SCOPE = "mining"
EXIT_OK = 0
EXIT_ERROR = 1
SHORT_SHA_LEN = 7
MAX_SUBJECT_LEN = 60


def register_mine_subparser(
    subparsers: "argparse._SubParsersAction[argparse.ArgumentParser]",
) -> None:
    """Attach the `mine` subcommand to the root argument parser."""
    parser = subparsers.add_parser("mine", help=CMD_MINE_HELP, description=CMD_MINE_HELP)
    parser.add_argument("repo", nargs="?", default=".", help=ARG_REPO_HELP)
    parser.add_argument("--max-tasks", type=int, default=DEFAULT_MAX_TASKS, help=ARG_MAX_TASKS_HELP)
    parser.add_argument("--since", default=None, help=ARG_SINCE_HELP)
    parser.add_argument(
        "--min-src-lines",
        type=int,
        default=DEFAULT_MIN_SRC_LINES,
        help=ARG_MIN_LINES_HELP,
    )
    parser.add_argument(
        "--max-src-lines",
        type=int,
        default=DEFAULT_MAX_SRC_LINES,
        help=ARG_MAX_LINES_HELP,
    )
    parser.add_argument("--json", action="store_true", dest="as_json", help=ARG_JSON_HELP)
    parser.add_argument("--out", default=None, help=ARG_OUT_HELP)
    parser.add_argument(
        "--adapter",
        default=ADAPTER_AUTO,
        choices=SUPPORTED_ADAPTERS,
        help=ARG_ADAPTER_HELP,
    )
    parser.add_argument(
        "--review-descriptions",
        action="store_true",
        dest="review_descriptions",
        help=ARG_REVIEW_DESC_HELP,
    )


def _format_candidate_row(candidate: CandidateCommit) -> str:
    short_sha = candidate.sha[:SHORT_SHA_LEN]
    lines_col = f"{candidate.src_lines}+{candidate.test_lines}"
    files_col = f"{len(candidate.src_files)}s/{len(candidate.test_files)}t"
    subject = candidate.subject
    if len(subject) > MAX_SUBJECT_LEN:
        subject = f"{subject[: MAX_SUBJECT_LEN - 3]}..."
    return (
        f"{short_sha:<7}  {candidate.date:<10}  {candidate.score:>3}  "
        f"{lines_col:<8}  {files_col:<8}  {subject}"
    )


def _render_output(candidates: list[CandidateCommit], as_json: bool, console: Console) -> None:
    if as_json:
        payload = [asdict(item) for item in candidates]
        console.say(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    if not candidates:
        console.say(EMPTY_RESULTS)
        return

    console.say(HEADER_SUMMARY.format(count=len(candidates), shown=len(candidates)))
    console.say(TABLE_HEADER)
    console.say(TABLE_SEPARATOR)
    for candidate in candidates:
        console.say(_format_candidate_row(candidate))


def _render_description_review(tasks: list[BuiltTask], console: Console) -> None:
    if not tasks:
        return
    console.say(REVIEW_HEADER)
    console.say(REVIEW_SEPARATOR)
    for built in tasks:
        spec = built.spec
        redacted = YES if built.description_sanitized else NO
        desc = spec.description
        if len(desc) > MAX_SUBJECT_LEN:
            desc = f"{desc[: MAX_SUBJECT_LEN - 3]}..."
        console.say(f"{spec.id:<27}  {spec.description_source:<24}  {redacted:<9}  {desc}")


def _save_tasks(
    candidates: list[CandidateCommit],
    repo_path: Path,
    out_dir: Path,
    criteria: MiningCriteria,
    patch_reader: PatchReader,
    writer: TaskWriter,
) -> list[BuiltTask]:
    logger = get_logger(LOGGER_SCOPE)
    repo_name = repo_path.resolve().name
    saved: list[BuiltTask] = []
    for candidate in candidates:
        try:
            built = build_task(candidate, repo_name, repo_path, patch_reader, criteria)
            writer.write(out_dir, built)
        except (HistoryReadError, TaskBuildError):
            logger.warn(MINE_TASK_SKIPPED, commit=candidate.sha[:SHORT_SHA_LEN])
            continue
        if built.description_sanitized:
            logger.info(MINE_DESC_SANITIZED, task_id=built.spec.id)
        logger.info(MINE_TASK_SAVED, task_id=built.spec.id)
        saved.append(built)
    return saved


def run_mine_command(
    args: argparse.Namespace,
    reader: CommitHistoryReader,
    console: Console,
    patch_reader: PatchReader,
    writer: TaskWriter,
    test_patterns: tuple[str, ...] | None = None,
    exclude_paths: tuple[str, ...] | None = None,
) -> int:
    """Execute the `mine` subcommand using the injected CommitHistoryReader."""
    logger = get_logger(LOGGER_SCOPE)
    criteria = MiningCriteria(
        min_src_lines=args.min_src_lines,
        max_src_lines=args.max_src_lines,
        max_tasks=args.max_tasks,
        since=args.since,
        test_patterns=DEFAULT_TEST_PATTERNS if test_patterns is None else test_patterns,
        exclude_paths=DEFAULT_EXCLUDE_PATHS if exclude_paths is None else exclude_paths,
    )
    if not criteria.is_valid():
        logger.warn(MINE_INVALID_CRITERIA)
        console.fail(ERR_INVALID_CRITERIA)
        return EXIT_ERROR

    repo_path = Path(args.repo)
    logger.info(MINE_STARTED, max_tasks=criteria.max_tasks, since=criteria.since)

    try:
        commits = reader.read_commits(repo_path, since=criteria.since)
    except InvalidRepositoryError:
        logger.warn(MINE_INVALID_REPO)
        console.fail(ERR_INVALID_REPO)
        return EXIT_ERROR
    except HistoryReadError:
        logger.error(MINE_GIT_FAILED)
        console.fail(ERR_GIT_FAILED)
        return EXIT_ERROR

    logger.debug(MINE_D_COMMITS_READ, total_commits=len(commits))
    candidates = select_candidates(commits, criteria)
    logger.info(MINE_COMPLETED, candidates=len(candidates))

    _render_output(candidates, as_json=bool(args.as_json), console=console)

    if args.out is not None:
        out_dir = Path(args.out)
        saved = _save_tasks(candidates, repo_path, out_dir, criteria, patch_reader, writer)
        if not args.as_json:
            console.say(TASKS_SAVED.format(count=len(saved), total=len(candidates), path=out_dir))
            if getattr(args, "review_descriptions", False):
                _render_description_review(saved, console)
    return EXIT_OK
