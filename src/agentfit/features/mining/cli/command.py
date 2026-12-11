"""CLI subcommand registration and formatting for `agentfit mine`."""

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from agentfit.core.logging import get_logger
from agentfit.core.output import Console
from agentfit.features.mining.domain.filters import select_candidates
from agentfit.features.mining.domain.models import (
    DEFAULT_MAX_SRC_LINES,
    DEFAULT_MAX_TASKS,
    DEFAULT_MIN_SRC_LINES,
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
from agentfit.features.mining.domain.task_builder import build_task
from agentfit.features.mining.strings import (
    ARG_JSON_HELP,
    ARG_MAX_LINES_HELP,
    ARG_MAX_TASKS_HELP,
    ARG_MIN_LINES_HELP,
    ARG_OUT_HELP,
    ARG_REPO_HELP,
    ARG_SINCE_HELP,
    CMD_MINE_HELP,
    EMPTY_RESULTS,
    ERR_GIT_FAILED,
    ERR_INVALID_CRITERIA,
    ERR_INVALID_REPO,
    HEADER_SUMMARY,
    MINE_COMPLETED,
    MINE_D_COMMITS_READ,
    MINE_GIT_FAILED,
    MINE_INVALID_CRITERIA,
    MINE_INVALID_REPO,
    MINE_STARTED,
    MINE_TASK_SAVED,
    MINE_TASK_SKIPPED,
    TABLE_HEADER,
    TABLE_SEPARATOR,
    TASKS_SAVED,
)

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


def _save_tasks(
    candidates: list[CandidateCommit],
    repo_path: Path,
    out_dir: Path,
    criteria: MiningCriteria,
    patch_reader: PatchReader,
    writer: TaskWriter,
) -> int:
    logger = get_logger(LOGGER_SCOPE)
    repo_name = repo_path.resolve().name
    saved = 0
    for candidate in candidates:
        try:
            built = build_task(candidate, repo_name, repo_path, patch_reader, criteria)
            writer.write(out_dir, built)
        except (HistoryReadError, TaskBuildError):
            logger.warn(MINE_TASK_SKIPPED, commit=candidate.sha[:SHORT_SHA_LEN])
            continue
        logger.info(MINE_TASK_SAVED, task_id=built.spec.id)
        saved += 1
    return saved


def run_mine_command(
    args: argparse.Namespace,
    reader: CommitHistoryReader,
    console: Console,
    patch_reader: PatchReader,
    writer: TaskWriter,
) -> int:
    """Execute the `mine` subcommand using the injected CommitHistoryReader."""
    logger = get_logger(LOGGER_SCOPE)
    criteria = MiningCriteria(
        min_src_lines=args.min_src_lines,
        max_src_lines=args.max_src_lines,
        max_tasks=args.max_tasks,
        since=args.since,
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
            console.say(TASKS_SAVED.format(count=saved, total=len(candidates), path=out_dir))
    return EXIT_OK
