"""File-based emergency halt switch for `agentfit factory --halt`."""

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

HALT_FILE_NAME = ".agentfit.halt"


@dataclass(frozen=True)
class HaltState:
    """Current halt status of a factory state directory."""

    halted: bool
    reason: str = ""
    timestamp: str = ""


def halt_file_path(state_dir: Path) -> Path:
    """Return the canonical path to the halt lock file."""
    return state_dir / HALT_FILE_NAME


def request_halt(state_dir: Path, reason: str) -> Path:
    """Activate the factory halt switch by writing the lock file."""
    state_dir.mkdir(parents=True, exist_ok=True)
    path = halt_file_path(state_dir)
    payload = {
        "halted": True,
        "reason": reason.strip(),
        "timestamp": datetime.now(UTC).isoformat(),
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return path


def clear_halt(state_dir: Path) -> bool:
    """Clear the halt lock file if present; return True if a halt was active."""
    path = halt_file_path(state_dir)
    if path.is_file():
        path.unlink()
        return True
    return False


def is_halted(state_dir: Path) -> HaltState:
    """Check whether the factory halt switch is currently active (fail-closed if unreadable)."""
    path = halt_file_path(state_dir)
    if not path.exists():
        return HaltState(halted=False)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return HaltState(halted=True, reason="unreadable_halt_file")
    if not isinstance(data, dict):
        return HaltState(halted=True, reason="malformed_halt_file")
    return HaltState(
        halted=True,
        reason=str(data.get("reason", "")),
        timestamp=str(data.get("timestamp", "")),
    )
