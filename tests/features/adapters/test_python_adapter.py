"""Unit tests for PythonPytestAdapter metadata and detection."""

from pathlib import Path

from agentfit.features.adapters.data.python_pytest import PythonPytestAdapter


def test_python_adapter_metadata_and_detection(tmp_path: Path) -> None:
    adapter = PythonPytestAdapter()
    assert adapter.detect(tmp_path) is False
    (tmp_path / "pyproject.toml").write_text("[project]\nname='x'\n", encoding="utf-8")
    assert adapter.detect(tmp_path) is True
    assert "**/test_*.py" in adapter.test_file_patterns()
    assert "**/.venv/**" in adapter.exclude_patterns()
    assert "@pytest.mark.skip" in adapter.hacking_patterns()
    assert "python" in adapter.docker_image()
