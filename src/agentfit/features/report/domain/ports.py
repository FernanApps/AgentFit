"""Boundary contract for reading stored run.json records."""

from pathlib import Path
from typing import Protocol

from agentfit.features.report.domain.models import RunSummaryItem


class RunReader(Protocol):
    """Port that loads validated run records from disk."""

    def read_runs(self, runs_dir: Path) -> tuple[list[RunSummaryItem], int]:
        """Return (valid_runs, skipped_malformed_count)."""
        ...
