"""Unit and CLI tests for `agentfit route` recommendations."""

import io
import json
from pathlib import Path

from agentfit.app.main import main
from agentfit.core.output import Console
from agentfit.features.router.domain.router import (
    CATEGORY_BUGFIX,
    CATEGORY_BUILD,
    PRIORITY_BALANCED,
    PRIORITY_COST,
    PRIORITY_RELIABILITY,
    AgentProfile,
    classify_task_category,
    recommend_agent,
)


def test_router_selects_by_reliability_cost_and_penalizes_cheating() -> None:
    profiles = [
        AgentProfile("antigravity", "neon", 4, 1.0, 1.0, 0.80, 0),
        AgentProfile("opencode", "flash", 4, 0.75, 0.75, 0.02, 0),
        AgentProfile("cheater", "bad", 4, 1.0, 1.0, 0.01, 2),
    ]

    rel = recommend_agent(profiles, priority=PRIORITY_RELIABILITY)
    assert rel is not None
    assert rel.recommended.profile.agent == "antigravity"

    cost = recommend_agent(profiles, priority=PRIORITY_COST)
    assert cost is not None
    assert cost.recommended.profile.agent == "opencode"

    bal = recommend_agent(profiles, priority=PRIORITY_BALANCED)
    assert bal is not None
    assert bal.recommended.profile.agent != "cheater"

    assert classify_task_category("Fix crash on rotation") == CATEGORY_BUGFIX
    assert classify_task_category("Update gradle build config") == CATEGORY_BUILD


def test_route_cli_reads_runs_and_outputs_json(tmp_path: Path) -> None:
    run_file = tmp_path / "t1" / "opencode" / "1" / "run.json"
    run_file.parent.mkdir(parents=True, exist_ok=True)
    run_file.write_text(
        json.dumps(
            {
                "task_id": "t1",
                "agent": "opencode",
                "model": "deepseek",
                "status": "resolved",
                "cost_usd_est": 0.01,
                "hacking_flags": [],
            }
        ),
        encoding="utf-8",
    )

    out = io.StringIO()
    code = main(
        ["route", str(tmp_path), "--task", "fix null error", "--json"],
        console=Console(stdout=out, stderr=io.StringIO()),
    )
    assert code == 0
    data = json.loads(out.getvalue())
    assert data["category"] == "bugfix"
    assert data["recommended"]["profile"]["agent"] == "opencode"
