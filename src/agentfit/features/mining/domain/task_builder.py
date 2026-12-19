"""Builds a task from a candidate commit: initial state, hidden tests and solution."""

import re
from pathlib import Path, PurePosixPath

from agentfit.features.mining.domain.describer import describe_task
from agentfit.features.mining.domain.filters import SIGNAL_BUGFIX
from agentfit.features.mining.domain.models import CandidateCommit, MiningCriteria
from agentfit.features.mining.domain.ports import PatchReader, TaskBuildError
from agentfit.features.mining.domain.task import (
    CATEGORY_BUGFIX,
    CATEGORY_UNCLASSIFIED,
    DIFFICULTY_EASY,
    DIFFICULTY_HARD,
    DIFFICULTY_MEDIUM,
    EASY_MAX_LINES,
    HARD_MIN_FILES,
    HARD_MIN_LINES,
    SOLUTION_PATCH_FILE,
    TASK_STATUS_UNVALIDATED,
    TESTS_PATCH_FILE,
    BuiltTask,
    TaskScope,
    TaskSource,
    TaskSpec,
)

SHORT_SHA_LEN = 8
FALLBACK_REPO_SLUG = "repo"
RECURSIVE_SUFFIX = "/**"
_SLUG_RE = re.compile(r"[^a-z0-9]+")


def slugify(name: str) -> str:
    """Lowercase ASCII slug usable as a directory name."""
    slug = _SLUG_RE.sub("-", name.lower()).strip("-")
    return slug or FALLBACK_REPO_SLUG


def estimate_difficulty(src_lines: int, src_file_count: int) -> str:
    """Estimate difficulty from diff size and number of source files touched."""
    if src_lines >= HARD_MIN_LINES or src_file_count >= HARD_MIN_FILES:
        return DIFFICULTY_HARD
    if src_lines <= EASY_MAX_LINES and src_file_count == 1:
        return DIFFICULTY_EASY
    return DIFFICULTY_MEDIUM


def _allowed_scope(src_files: tuple[str, ...]) -> tuple[str, ...]:
    allowed: list[str] = []
    for path in src_files:
        parent = PurePosixPath(path).parent.as_posix()
        entry = path if parent == "." else f"{parent}{RECURSIVE_SUFFIX}"
        if entry not in allowed:
            allowed.append(entry)
    return tuple(allowed)


def build_task(
    candidate: CandidateCommit,
    repo_name: str,
    repo_path: Path,
    patch_reader: PatchReader,
    criteria: MiningCriteria,
) -> BuiltTask:
    """Split a candidate commit into solution patch and hidden tests patch."""
    solution = patch_reader.read_patch(
        repo_path, candidate.parent_sha, candidate.sha, candidate.src_files
    )
    tests = patch_reader.read_patch(
        repo_path, candidate.parent_sha, candidate.sha, candidate.test_files
    )
    if not solution.strip() or not tests.strip():
        raise TaskBuildError(candidate.sha)

    described = describe_task(candidate.subject, solution, tests)
    is_bugfix = SIGNAL_BUGFIX in candidate.signals
    spec = TaskSpec(
        id=f"{slugify(repo_name)}-{candidate.sha[:SHORT_SHA_LEN]}",
        source=TaskSource(
            repo_name=repo_name,
            commit=candidate.sha,
            parent=candidate.parent_sha,
            date=candidate.date,
        ),
        category=CATEGORY_BUGFIX if is_bugfix else CATEGORY_UNCLASSIFIED,
        description=described.description,
        description_source=described.source,
        hidden_tests=candidate.test_files,
        fail_to_pass=(),
        pass_to_pass=(),
        scope=TaskScope(
            allowed=_allowed_scope(candidate.src_files),
            forbidden=criteria.test_patterns,
        ),
        reference_solution=SOLUTION_PATCH_FILE,
        hidden_tests_patch=TESTS_PATCH_FILE,
        difficulty=estimate_difficulty(candidate.src_lines, len(candidate.src_files)),
        status=TASK_STATUS_UNVALIDATED,
    )
    return BuiltTask(
        spec=spec,
        solution_patch=solution,
        tests_patch=tests,
        description_sanitized=described.sanitized,
    )
