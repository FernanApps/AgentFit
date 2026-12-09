"""Pure unit tests for mining filters and priority scoring."""

from agentfit.features.mining.domain.filters import evaluate_commit, select_candidates
from agentfit.features.mining.domain.models import (
    CommitRecord,
    FileChange,
    MiningCriteria,
)


def _make_commit(
    *,
    sha: str = "abc1234567890",
    parent_sha: str = "0001112223334",
    date: str = "2026-11-10",
    subject: str = "fix(auth): handle empty token #42",
    parent_count: int = 1,
    files: tuple[FileChange, ...] = (
        FileChange(path="src/auth/token.py", added=12, deleted=3),
        FileChange(path="tests/auth/test_token.py", added=18, deleted=0),
    ),
) -> CommitRecord:
    return CommitRecord(
        sha=sha,
        parent_sha=parent_sha,
        date=date,
        subject=subject,
        parent_count=parent_count,
        files=files,
    )


def test_accepts_valid_bugfix_commit_with_src_and_tests() -> None:
    commit = _make_commit()
    candidate = evaluate_commit(commit, MiningCriteria())

    assert candidate is not None
    assert candidate.src_lines == 15
    assert candidate.test_lines == 18
    assert candidate.src_files == ("src/auth/token.py",)
    assert candidate.test_files == ("tests/auth/test_token.py",)
    assert "bugfix_keyword" in candidate.signals
    assert "issue_ref" in candidate.signals


def test_rejects_merge_commit() -> None:
    commit = _make_commit(parent_count=2)
    assert evaluate_commit(commit, MiningCriteria()) is None


def test_rejects_commit_without_tests() -> None:
    commit = _make_commit(files=(FileChange(path="src/auth/token.py", added=20, deleted=0),))
    assert evaluate_commit(commit, MiningCriteria()) is None


def test_rejects_commit_with_only_tests() -> None:
    commit = _make_commit(files=(FileChange(path="tests/test_token.py", added=20, deleted=0),))
    assert evaluate_commit(commit, MiningCriteria()) is None


def test_rejects_commit_outside_src_line_bounds() -> None:
    too_small = _make_commit(
        files=(
            FileChange(path="src/app.py", added=2, deleted=1),
            FileChange(path="tests/test_app.py", added=10, deleted=0),
        )
    )
    too_large = _make_commit(
        files=(
            FileChange(path="src/app.py", added=250, deleted=10),
            FileChange(path="tests/test_app.py", added=10, deleted=0),
        )
    )
    criteria = MiningCriteria(min_src_lines=5, max_src_lines=200)

    assert evaluate_commit(too_small, criteria) is None
    assert evaluate_commit(too_large, criteria) is None


def test_excludes_generated_paths_and_lockfiles() -> None:
    commit = _make_commit(
        files=(
            FileChange(path="generated/client.py", added=30, deleted=0),
            FileChange(path="uv.lock", added=100, deleted=0),
            FileChange(path="tests/test_client.py", added=15, deleted=0),
        )
    )
    assert evaluate_commit(commit, MiningCriteria()) is None


def test_rejects_formatting_or_dependency_bump_commits() -> None:
    style_commit = _make_commit(subject="style(core): format imports with ruff")
    deps_commit = _make_commit(subject="chore(deps): bump pytest to 9.2.0")

    assert evaluate_commit(style_commit, MiningCriteria()) is None
    assert evaluate_commit(deps_commit, MiningCriteria()) is None


def test_select_candidates_ranks_by_score_then_recency_and_respects_limit() -> None:
    low_score = _make_commit(sha="1111111", date="2026-12-01", subject="feat: add export")
    high_older = _make_commit(sha="2222222", date="2026-10-01", subject="fix: crash on #12")
    high_newer = _make_commit(sha="3333333", date="2026-11-15", subject="fix: null check #99")

    ranked = select_candidates([low_score, high_older, high_newer], MiningCriteria(max_tasks=2))

    assert [item.sha for item in ranked] == ["3333333", "2222222"]
