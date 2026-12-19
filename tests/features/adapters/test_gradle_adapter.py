"""Unit tests for GradleAdapter detection and JUnit XML parsing."""

import os
from pathlib import Path

from agentfit.features.adapters.data.gradle import (
    GradleAdapter,
    collect_junit_outcomes,
    parse_junit_xml_text,
    resolve_gradle_executable,
)

SAMPLE_JUNIT_XML = """<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="com.example.ProfileStateTest" tests="4" failures="1" errors="1" skipped="1">
  <testcase name="loadsUser" classname="com.example.ProfileStateTest" time="0.01"/>
  <testcase name="keepsStateOnRotation" classname="com.example.ProfileStateTest" time="0.02">
    <failure message="expected true">AssertionError</failure>
  </testcase>
  <testcase name="handlesNullPayload" classname="com.example.ProfileStateTest" time="0.01">
    <error message="NPE">NullPointerException</error>
  </testcase>
  <testcase name="legacyFlow" classname="com.example.ProfileStateTest" time="0.0">
    <skipped/>
  </testcase>
</testsuite>
"""


def test_parses_junit_xml_outcomes() -> None:
    outcomes = parse_junit_xml_text(SAMPLE_JUNIT_XML)
    assert outcomes == {
        "com.example.ProfileStateTest.loadsUser": "passed",
        "com.example.ProfileStateTest.keepsStateOnRotation": "failed",
        "com.example.ProfileStateTest.handlesNullPayload": "error",
        "com.example.ProfileStateTest.legacyFlow": "skipped",
    }


def test_malformed_junit_xml_fails_closed() -> None:
    assert parse_junit_xml_text("<testsuite><broken") == {}


def test_collects_junit_outcomes_across_modules(tmp_path: Path) -> None:
    report_dir = tmp_path / "shared" / "build" / "test-results" / "test"
    report_dir.mkdir(parents=True)
    (report_dir / "TEST-ProfileStateTest.xml").write_text(SAMPLE_JUNIT_XML, encoding="utf-8")

    outcomes = collect_junit_outcomes(tmp_path)
    assert outcomes["com.example.ProfileStateTest.loadsUser"] == "passed"
    assert outcomes["com.example.ProfileStateTest.keepsStateOnRotation"] == "failed"


def test_resolves_gradle_wrapper_when_present(tmp_path: Path) -> None:
    assert resolve_gradle_executable(tmp_path) == "gradle"
    wrapper_name = "gradlew.bat" if os.name == "nt" else "gradlew"
    wrapper = tmp_path / wrapper_name
    wrapper.write_text("", encoding="utf-8")
    assert resolve_gradle_executable(tmp_path) == str(wrapper)


def test_gradle_adapter_metadata_and_detection(tmp_path: Path) -> None:
    adapter = GradleAdapter()
    assert adapter.detect(tmp_path) is False
    (tmp_path / "settings.gradle.kts").write_text("", encoding="utf-8")
    assert adapter.detect(tmp_path) is True
    assert "**/*Test.kt" in adapter.test_file_patterns()
    assert "**/build/**" in adapter.exclude_patterns()
    assert "@Ignore" in adapter.hacking_patterns()
    assert "gradle" in adapter.docker_image()
