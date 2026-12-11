"""Unit tests for the task builder (domain) with a fake patch reader."""

from collections.abc import Sequence
from pathlib import Path

import pytest

from agentfit.features.mining.domain.models import CandidateCommit, MiningCriteria
from agentfit.features.mining.domain.ports import TaskBuildError
from agentfit.features.mining.domain.task_builder import (
    build_task,
    estimate_difficulty,
    slugify,
)


class FakePatchReader:
    def __init__(self, empty_for: str | None = None) -> None:
        self._empty_for = empty_for

    def read_patch(self, repo_path: Path, parent_sha: str, sha: str, paths: Sequence[str]) -> bytes:
        if self._empty_for is not None and self._empty_for in paths[0]:
            return b""
        return f"diff --git a/{paths[0]} b/{paths[0]}\n".encode()


def _candidate() -> CandidateCommit:
    return CandidateCommit(
        sha="abcdef1234567890",
        parent_sha="1234567890abcdef",
        date="2026-11-10",
        subject="fix(calc): guard division by zero #7",
        src_files=("src/calc.py", "README.md"),
        test_files=("tests/test_calc.py",),
        src_lines=40,
        test_lines=10,
        score=7,
        signals=("bugfix_keyword", "issue_ref"),
    )


def test_builds_task_with_expected_fields() -> None:
    built = build_task(_candidate(), "My Repo!", Path("."), FakePatchReader(), MiningCriteria())

    spec = built.spec
    assert spec.id == "my-repo-abcdef12"
    assert spec.category == "bugfix"
    assert spec.status == "unvalidated"
    assert spec.hidden_tests == ("tests/test_calc.py",)
    assert spec.scope.allowed == ("src/**", "README.md")
    assert spec.fail_to_pass == ()
    assert spec.difficulty == "medium"
    assert b"src/calc.py" in built.solution_patch
    assert b"tests/test_calc.py" in built.tests_patch


def test_rejects_empty_patches() -> None:
    with pytest.raises(TaskBuildError):
        build_task(
            _candidate(), "repo", Path("."), FakePatchReader(empty_for="src"), MiningCriteria()
        )


def test_slugify_and_difficulty_rules() -> None:
    assert slugify("  ¡¡¡ ") == "repo"
    assert estimate_difficulty(10, 1) == "easy"
    assert estimate_difficulty(50, 2) == "medium"
    assert estimate_difficulty(150, 1) == "hard"
    assert estimate_difficulty(20, 4) == "hard"
