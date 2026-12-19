"""Unit tests for AdapterRegistry detection and resolution."""

from pathlib import Path

import pytest

from agentfit.features.adapters.data.factory import default_adapter_registry
from agentfit.features.adapters.domain.models import (
    ADAPTER_AUTO,
    ADAPTER_GRADLE,
    ADAPTER_NPM,
    ADAPTER_PYTHON,
    AdapterError,
)


def test_detects_gradle_repo(tmp_path: Path) -> None:
    (tmp_path / "build.gradle.kts").write_text("plugins {}\n", encoding="utf-8")
    registry = default_adapter_registry()
    detected = registry.detect(tmp_path)
    assert detected is not None
    assert detected.name == ADAPTER_GRADLE


def test_detects_npm_repo(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text('{"name": "demo"}\n', encoding="utf-8")
    registry = default_adapter_registry()
    detected = registry.detect(tmp_path)
    assert detected is not None
    assert detected.name == ADAPTER_NPM


def test_detects_python_repo(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'demo'\n", encoding="utf-8")
    registry = default_adapter_registry()
    detected = registry.detect(tmp_path)
    assert detected is not None
    assert detected.name == ADAPTER_PYTHON


def test_resolve_uses_explicit_name_or_fallback(tmp_path: Path) -> None:
    registry = default_adapter_registry()
    assert registry.detect(tmp_path) is None
    assert registry.resolve(ADAPTER_AUTO, tmp_path) is None

    fallback = registry.resolve(ADAPTER_AUTO, tmp_path, default=ADAPTER_PYTHON)
    assert fallback is not None
    assert fallback.name == ADAPTER_PYTHON

    explicit = registry.resolve(ADAPTER_NPM, tmp_path)
    assert explicit is not None
    assert explicit.name == ADAPTER_NPM


def test_get_rejects_unknown_adapter() -> None:
    registry = default_adapter_registry()
    with pytest.raises(AdapterError):
        registry.get("rust")
