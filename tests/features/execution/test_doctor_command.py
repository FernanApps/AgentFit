"""Unit tests for `agentfit doctor` CLI command."""

import io
import unittest

from agentfit.core.output import Console
from agentfit.features.execution.cli.doctor_command import run_doctor_command
from agentfit.features.execution.data.doctor_probes import DoctorCheck
from agentfit.features.execution.strings import DOCTOR_STATUS_MISSING, DOCTOR_STATUS_OK


class DoctorCommandTest(unittest.TestCase):
    def test_returns_zero_when_git_and_at_least_one_agent_are_ready(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        checks = (
            DoctorCheck(name="git", ok=True, detail="git version 2.47", required=True),
            DoctorCheck(name="docker", ok=False, detail="daemon detenido"),
            DoctorCheck(name="agent:opencode", ok=True, detail="2.5.1", is_agent=True),
            DoctorCheck(name="agent:claude", ok=False, detail="no encontrado", is_agent=True),
        )
        code = run_doctor_command(Console(stdout=out, stderr=err), checks_provider=lambda: checks)
        self.assertEqual(code, 0)
        self.assertIn(DOCTOR_STATUS_OK, out.getvalue())
        self.assertIn(DOCTOR_STATUS_MISSING, out.getvalue())
        self.assertEqual(err.getvalue(), "")

    def test_returns_error_when_no_agent_is_installed(self) -> None:
        out = io.StringIO()
        err = io.StringIO()
        checks = (
            DoctorCheck(name="git", ok=True, detail="git version 2.47", required=True),
            DoctorCheck(name="agent:opencode", ok=False, detail="no encontrado", is_agent=True),
        )
        code = run_doctor_command(Console(stdout=out, stderr=err), checks_provider=lambda: checks)
        self.assertEqual(code, 1)
        self.assertNotEqual(err.getvalue().strip(), "")


if __name__ == "__main__":
    unittest.main()
