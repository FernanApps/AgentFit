"""Integration tests for AcpAgentRunner against a real subprocess fake ACP server."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

from agentfit.features.execution.data.acp_client import AcpAgentRunner
from agentfit.features.execution.domain.models import BudgetLimits

FAKE_SERVER = Path(__file__).with_name("fake_acp_agent.py")


class AcpClientIntegrationTest(unittest.TestCase):
    def test_happy_session_enforces_policy_writes_file_records_jsonl_and_redacts_secrets(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp) / "work"
            workdir.mkdir()
            (Path(tmp) / "outside.txt").write_text("TOP_SECRET", encoding="utf-8")

            runner = AcpAgentRunner(
                agent_name="opencode",
                command_override=(sys.executable, str(FAKE_SERVER), "happy"),
            )
            runner.ensure_ready()
            result = runner.run(
                workdir=workdir,
                prompt="Fix hello.txt",
                model="fake-model",
                budget=BudgetLimits(max_seconds=15, max_steps=10, max_total_usd=1.0),
            )

            self.assertEqual(result.exit_code, 0)
            self.assertFalse(result.timed_out)
            self.assertFalse(result.budget_exceeded)
            self.assertEqual(result.steps, 1)
            self.assertEqual(result.tokens_in, 1200)
            self.assertEqual(result.tokens_out, 300)
            self.assertEqual(result.tokens_reasoning, 450)
            self.assertAlmostEqual(result.cost_usd_est, 0.0125)
            self.assertEqual((workdir / "hello.txt").read_text(encoding="utf-8"), "fixed\n")

            recording_text = "\n".join(result.recording_lines)
            self.assertNotIn("SUPER_SECRET_CANARY_VALUE", recording_text)
            self.assertNotIn("TOP_SECRET", recording_text)
            self.assertIn("[REDACTED]", recording_text)

            frames = [json.loads(line) for line in result.recording_lines]
            policy_frames = [f for f in frames if f["dir"] == "policy"]
            self.assertEqual(len(policy_frames), 2)
            self.assertTrue(policy_frames[0]["msg"]["allowed"])
            self.assertFalse(policy_frames[1]["msg"]["allowed"])

    def test_budget_exceeded_cancels_session_when_steps_exceed_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp)
            runner = AcpAgentRunner(
                agent_name="opencode",
                command_override=(sys.executable, str(FAKE_SERVER), "over_steps"),
            )
            result = runner.run(
                workdir=workdir,
                prompt="Do work",
                model="",
                budget=BudgetLimits(max_seconds=15, max_steps=2, max_total_usd=1.0),
            )
            self.assertTrue(result.budget_exceeded)
            self.assertFalse(result.timed_out)
            self.assertGreater(result.steps, 2)

    def test_timeout_cancels_and_terminates_stalled_agent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workdir = Path(tmp)
            runner = AcpAgentRunner(
                agent_name="opencode",
                command_override=(sys.executable, str(FAKE_SERVER), "timeout"),
            )
            result = runner.run(
                workdir=workdir,
                prompt="Stall",
                model="",
                budget=BudgetLimits(max_seconds=1, max_steps=10, max_total_usd=1.0),
            )
            self.assertTrue(result.timed_out)
            self.assertEqual(result.error_detail, "timeout")


if __name__ == "__main__":
    unittest.main()
