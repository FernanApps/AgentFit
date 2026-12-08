"""Unit tests for the minimal CLI entry point."""

import contextlib
from importlib.metadata import version
import io
import unittest

from agentfit.app.main import PACKAGE_NAME, main
from agentfit.app.strings import CLI_DESCRIPTION


class CliEntryPointTest(unittest.TestCase):
    def test_version_flag_outputs_package_version_and_returns_zero(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exit_code = main(["--version"])

        expected_version = version(PACKAGE_NAME)
        self.assertEqual(exit_code, 0)
        self.assertEqual(buffer.getvalue().strip(), f"agentfit {expected_version}")

    def test_no_arguments_outputs_help_and_returns_zero(self) -> None:
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exit_code = main([])

        self.assertEqual(exit_code, 0)
        self.assertIn(CLI_DESCRIPTION, buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
