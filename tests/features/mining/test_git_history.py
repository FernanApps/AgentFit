"""Integration tests for GitCommitHistoryReader and the `agentfit mine` CLI."""

import io
import json
import subprocess
from pathlib import Path

import pytest

from agentfit.app.main import main
from agentfit.core.output import Console
from agentfit.features.mining.data.git_history import GitCommitHistoryReader
from agentfit.features.mining.domain.ports import InvalidRepositoryError


def _git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )


def _init_sample_repo(repo: Path) -> None:
    _git(repo, "init")
    _git(repo, "config", "user.name", "Test User")
    _git(repo, "config", "user.email", "test@example.com")

    # Initial commit (root commit has 0 parents, must be ignored by miner)
    (repo / "src").mkdir()
    (repo / "tests").mkdir()
    (repo / "src" / "calc.py").write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
    (repo / "tests" / "test_calc.py").write_text(
        "def test_add():\n    assert True\n", encoding="utf-8"
    )
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "chore: initial commit")

    # Candidate bugfix commit (touches src >= 5 lines and tests)
    (repo / "src" / "calc.py").write_text(
        "def add(a, b):\n"
        "    return a + b\n\n"
        "def safe_div(a, b):\n"
        "    if b == 0:\n"
        "        raise ValueError('zero')\n"
        "    return a / b\n",
        encoding="utf-8",
    )
    (repo / "tests" / "test_calc.py").write_text(
        "def test_add():\n    assert True\n\ndef test_safe_div():\n    assert True\n",
        encoding="utf-8",
    )
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "fix(calc): guard division by zero #7")

    # Noise commit (only source, no test)
    (repo / "src" / "notes.py").write_text("VALUE = 1\n" * 10, encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", "chore: add notes without tests")


def test_git_reader_rejects_non_git_directory(tmp_path: Path) -> None:
    reader = GitCommitHistoryReader()
    with pytest.raises(InvalidRepositoryError):
        reader.read_commits(tmp_path)


def test_mine_cli_finds_expected_candidate_in_real_git_repo(tmp_path: Path) -> None:
    _init_sample_repo(tmp_path)
    out = io.StringIO()
    err = io.StringIO()

    exit_code = main(
        ["mine", str(tmp_path), "--json"],
        console=Console(stdout=out, stderr=err),
    )

    assert exit_code == 0
    assert err.getvalue() == ""
    data = json.loads(out.getvalue())
    assert len(data) == 1
    assert data[0]["subject"] == "fix(calc): guard division by zero #7"
    assert data[0]["src_files"] == ["src/calc.py"]
    assert data[0]["test_files"] == ["tests/test_calc.py"]


def test_mine_cli_returns_error_on_invalid_repo(tmp_path: Path) -> None:
    out = io.StringIO()
    err = io.StringIO()

    exit_code = main(["mine", str(tmp_path)], console=Console(stdout=out, stderr=err))

    assert exit_code == 1
    assert "repositorio git válido" in err.getvalue()
