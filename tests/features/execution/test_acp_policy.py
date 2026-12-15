"""Unit tests for the common ACP permission policy, protocol telemetry and agent registry."""

import json
import tempfile
import unittest
from pathlib import Path

from agentfit.features.execution.data.acp_protocol import (
    DIR_IN,
    AcpSessionTelemetry,
    format_recording_line,
)
from agentfit.features.execution.data.acp_registry import (
    ACP_SUPPORTED_AGENTS,
    AcpAgentSpec,
    get_acp_agent_spec,
    resolve_acp_command,
)
from agentfit.features.execution.domain.acp_policy import (
    evaluate_permission_request,
    is_command_allowed,
    is_path_inside_workdir,
)
from agentfit.features.execution.domain.ports import SandboxUnavailableError


class AcpPolicyTest(unittest.TestCase):
    def test_path_confinement_allows_only_non_sensitive_paths_inside_workdir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp) / "repo"
            workdir.mkdir()
            self.assertTrue(is_path_inside_workdir("src/app.py", workdir))
            self.assertTrue(is_path_inside_workdir(str(workdir / "src" / "app.py"), workdir))
            self.assertFalse(is_path_inside_workdir("../outside.py", workdir))
            self.assertFalse(is_path_inside_workdir(str(Path(tmp) / "outside.py"), workdir))
            self.assertFalse(is_path_inside_workdir(".env", workdir))
            self.assertFalse(is_path_inside_workdir("config/.env.local", workdir))
            self.assertFalse(is_path_inside_workdir("", workdir))

    def test_command_allowlist_blocks_chaining_and_network_tools(self) -> None:
        self.assertTrue(is_command_allowed("pytest -q"))
        self.assertTrue(is_command_allowed("uv run pytest"))
        self.assertTrue(is_command_allowed("git status"))
        self.assertTrue(is_command_allowed("git diff"))
        self.assertTrue(is_command_allowed("./gradlew test"))
        self.assertFalse(is_command_allowed("curl https://example.com"))
        self.assertFalse(is_command_allowed("pytest && curl https://example.com"))
        self.assertFalse(is_command_allowed("pytest; cat .env"))
        self.assertFalse(is_command_allowed("git push origin main"))
        self.assertFalse(is_command_allowed("python -c 'print(1)' > out.txt"))

    def test_evaluate_permission_request_selects_allow_once_and_reject_once(self) -> None:
        options = [
            {"optionId": "always", "kind": "allow_always"},
            {"optionId": "once", "kind": "allow_once"},
            {"optionId": "deny-once", "kind": "reject_once"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp)
            allowed = evaluate_permission_request(
                {
                    "toolCall": {"kind": "edit", "locations": [{"path": "src/main.py"}]},
                    "options": options,
                },
                workdir,
            )
            self.assertTrue(allowed.allowed)
            self.assertEqual(allowed.option_id, "once")

            denied_outside = evaluate_permission_request(
                {
                    "toolCall": {"kind": "edit", "locations": [{"path": "../secret.py"}]},
                    "options": options,
                },
                workdir,
            )
            self.assertFalse(denied_outside.allowed)
            self.assertEqual(denied_outside.option_id, "deny-once")

            denied_fetch = evaluate_permission_request(
                {"toolCall": {"kind": "fetch"}, "options": options},
                workdir,
            )
            self.assertFalse(denied_fetch.allowed)
            self.assertEqual(denied_fetch.reason, "network_fetch_denied")

            denied_missing = evaluate_permission_request({"options": options}, workdir)
            self.assertFalse(denied_missing.allowed)


class AcpProtocolAndRegistryTest(unittest.TestCase):
    def test_recording_line_redacts_sensitive_keys(self) -> None:
        line = format_recording_line(DIR_IN, {"token": "abc123", "status": "ok"})
        parsed = json.loads(line)
        self.assertEqual(parsed["dir"], DIR_IN)
        self.assertEqual(parsed["msg"]["token"], "[REDACTED]")
        self.assertEqual(parsed["msg"]["status"], "ok")
        self.assertNotIn("abc123", line)

    def test_telemetry_deduplicates_tool_call_ids_and_extracts_reasoning_tokens(self) -> None:
        telemetry = AcpSessionTelemetry()
        telemetry.observe_update({"update": {"sessionUpdate": "tool_call", "toolCallId": "t1"}})
        telemetry.observe_update({"update": {"sessionUpdate": "tool_call", "toolCallId": "t1"}})
        telemetry.observe_update({"update": {"sessionUpdate": "tool_call", "toolCallId": "t2"}})
        telemetry.observe_update(
            {
                "update": {
                    "sessionUpdate": "usage_update",
                    "inputTokens": 500,
                    "outputTokens": 100,
                    "thoughtTokens": 250,
                    "costUsd": 0.02,
                }
            }
        )
        self.assertEqual(telemetry.steps, 2)
        self.assertEqual(telemetry.tokens_in, 500)
        self.assertEqual(telemetry.tokens_out, 100)
        self.assertEqual(telemetry.tokens_reasoning, 250)
        self.assertAlmostEqual(telemetry.cost_usd_est, 0.02)

    def test_registry_contains_four_planned_agents_and_fails_closed_when_missing(self) -> None:
        self.assertEqual(
            ACP_SUPPORTED_AGENTS,
            frozenset({"opencode", "antigravity", "claude", "codex"}),
        )
        for name in ACP_SUPPORTED_AGENTS:
            self.assertIsNotNone(get_acp_agent_spec(name))
        missing = AcpAgentSpec(name="missing", binary="agentfit-nonexistent-binary-xyz", args=())
        with self.assertRaises(SandboxUnavailableError):
            resolve_acp_command(missing)


if __name__ == "__main__":
    unittest.main()
