"""Unit tests for NpmAdapter detection, package.json scripts and output parsing."""

from pathlib import Path

from agentfit.features.adapters.data.npm import (
    NpmAdapter,
    parse_npm_test_output,
    read_package_scripts,
)

JEST_VITEST_OUTPUT = """
\x1b[32m✓\x1b[0m calculates subtotal correctly (4 ms)
\x1b[31m✕\x1b[0m rejects negative discount (12 ms)
○ skips legacy coupon format
"""

NODE_TAP_OUTPUT = """
TAP version 13
ok 1 - parses valid token
not ok 2 - rejects expired token
ok 3 - pending refresh flow # SKIP not implemented
"""


def test_parses_jest_and_vitest_output() -> None:
    outcomes = parse_npm_test_output(JEST_VITEST_OUTPUT)
    assert outcomes == {
        "calculates subtotal correctly": "passed",
        "rejects negative discount": "failed",
        "skips legacy coupon format": "skipped",
    }


def test_parses_node_tap_output() -> None:
    outcomes = parse_npm_test_output(NODE_TAP_OUTPUT)
    assert outcomes == {
        "parses valid token": "passed",
        "rejects expired token": "failed",
        "pending refresh flow": "skipped",
    }


def test_reads_package_scripts_fail_closed(tmp_path: Path) -> None:
    assert read_package_scripts(tmp_path) == {}

    pkg = tmp_path / "package.json"
    pkg.write_text("{broken json", encoding="utf-8")
    assert read_package_scripts(tmp_path) == {}

    pkg.write_text('{"scripts": {"test": "vitest run", "lint": "eslint ."}}', encoding="utf-8")
    assert read_package_scripts(tmp_path) == {"test": "vitest run", "lint": "eslint ."}


def test_npm_adapter_metadata_and_detection(tmp_path: Path) -> None:
    adapter = NpmAdapter()
    assert adapter.detect(tmp_path) is False
    (tmp_path / "package.json").write_text('{"name": "web"}', encoding="utf-8")
    assert adapter.detect(tmp_path) is True
    assert "**/*.test.ts" in adapter.test_file_patterns()
    assert "**/node_modules/**" in adapter.exclude_patterns()
    assert ".skip(" in adapter.hacking_patterns()
    assert "npm" in adapter.docker_image()
