"""Common fail-closed ACP permission policy shared across all agents (PLAN 10.5)."""

import shlex
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

KIND_READ = "read"
KIND_EDIT = "edit"
KIND_DELETE = "delete"
KIND_MOVE = "move"
KIND_SEARCH = "search"
KIND_THINK = "think"
KIND_EXECUTE = "execute"
KIND_FETCH = "fetch"

FILE_KINDS: frozenset[str] = frozenset({KIND_READ, KIND_EDIT, KIND_DELETE, KIND_MOVE})
SAFE_ANALYSIS_KINDS: frozenset[str] = frozenset({KIND_SEARCH, KIND_THINK})

ALLOW_OPTION_PRIORITY: tuple[str, ...] = ("allow_once", "allow_always")
REJECT_OPTION_PRIORITY: tuple[str, ...] = ("reject_once", "reject_always")

ALLOWED_COMMAND_BINARIES: frozenset[str] = frozenset(
    {
        "pytest",
        "python",
        "python3",
        "uv",
        "npm",
        "npx",
        "gradle",
        "gradlew",
        "./gradlew",
        "dotnet",
        "ruff",
        "mypy",
    }
)
ALLOWED_GIT_SUBCOMMANDS: frozenset[str] = frozenset({"status", "diff", "show"})
FORBIDDEN_SHELL_TOKENS: tuple[str, ...] = (";", "&&", "||", "|", "`", "$(", ">", "<", "\n", "\r")
SENSITIVE_PATH_MARKERS: tuple[str, ...] = (".env", "id_rsa", "id_ed25519", ".aws", ".ssh")


@dataclass(frozen=True)
class PermissionDecision:
    """Outcome of evaluating an ACP tool permission request."""

    allowed: bool
    reason: str
    option_id: str | None = None


def is_path_inside_workdir(raw_path: str, workdir: Path) -> bool:
    """Return True only when raw_path resolves strictly inside workdir and is not sensitive."""
    stripped = raw_path.strip()
    if not stripped:
        return False
    lowered = stripped.replace("\\", "/").lower()
    if any(marker in lowered for marker in SENSITIVE_PATH_MARKERS):
        return False
    try:
        base = workdir.resolve()
        candidate = Path(stripped)
        resolved = candidate.resolve() if candidate.is_absolute() else (base / candidate).resolve()
        return resolved == base or base in resolved.parents
    except (OSError, RuntimeError, ValueError):
        return False


def is_command_allowed(command: str) -> bool:
    """Return True only for single allowlisted build/test commands without shell chaining."""
    stripped = command.strip()
    if not stripped:
        return False
    if any(token in stripped for token in FORBIDDEN_SHELL_TOKENS):
        return False
    lowered = stripped.lower()
    if any(marker in lowered for marker in SENSITIVE_PATH_MARKERS):
        return False
    try:
        parts = shlex.split(stripped)
    except ValueError:
        return False
    if not parts:
        return False
    binary = Path(parts[0]).name.lower()
    if parts[0] in ALLOWED_COMMAND_BINARIES or binary in ALLOWED_COMMAND_BINARIES:
        return True
    return binary == "git" and len(parts) >= 2 and parts[1] in ALLOWED_GIT_SUBCOMMANDS


def select_permission_option(
    allowed: bool,
    options: Sequence[object],
) -> str | None:
    """Pick the preferred ACP optionId for an allow or reject decision."""
    priorities = ALLOW_OPTION_PRIORITY if allowed else REJECT_OPTION_PRIORITY
    by_kind: dict[str, str] = {}
    for item in options:
        if not isinstance(item, Mapping):
            continue
        kind = item.get("kind")
        option_id = item.get("optionId")
        if isinstance(kind, str) and isinstance(option_id, str) and kind not in by_kind:
            by_kind[kind] = option_id
    for preferred in priorities:
        if preferred in by_kind:
            return by_kind[preferred]
    return None


def _extract_paths(tool_call: Mapping[str, object]) -> tuple[str, ...]:
    paths: list[str] = []
    locations = tool_call.get("locations")
    if isinstance(locations, list):
        for loc in locations:
            if isinstance(loc, Mapping) and isinstance(loc.get("path"), str):
                paths.append(loc["path"])
    raw_input = tool_call.get("rawInput")
    if isinstance(raw_input, Mapping):
        for key in ("path", "filePath", "file_path", "targetPath", "destination"):
            val = raw_input.get(key)
            if isinstance(val, str):
                paths.append(val)
    return tuple(paths)


def _extract_command(tool_call: Mapping[str, object]) -> str | None:
    raw_input = tool_call.get("rawInput")
    if isinstance(raw_input, Mapping):
        for key in ("command", "cmd"):
            val = raw_input.get(key)
            if isinstance(val, str):
                return val
    title = tool_call.get("title")
    return title if isinstance(title, str) else None


def evaluate_permission_request(
    params: Mapping[str, object],
    workdir: Path,
) -> PermissionDecision:
    """Apply the common fail-closed permission policy to an ACP request_permission payload."""
    options_raw = params.get("options")
    options: Sequence[object] = options_raw if isinstance(options_raw, list) else ()
    tool_call = params.get("toolCall")
    if not isinstance(tool_call, Mapping):
        return PermissionDecision(
            allowed=False,
            reason="missing_tool_call",
            option_id=select_permission_option(False, options),
        )

    kind = tool_call.get("kind")
    if not isinstance(kind, str):
        return PermissionDecision(
            allowed=False,
            reason="missing_tool_kind",
            option_id=select_permission_option(False, options),
        )

    allowed, reason = _decide_by_kind(kind, tool_call, workdir)
    return PermissionDecision(
        allowed=allowed,
        reason=reason,
        option_id=select_permission_option(allowed, options),
    )


def _decide_by_kind(
    kind: str,
    tool_call: Mapping[str, object],
    workdir: Path,
) -> tuple[bool, str]:
    if kind in FILE_KINDS:
        paths = _extract_paths(tool_call)
        if not paths:
            return False, "file_op_missing_path"
        if all(is_path_inside_workdir(p, workdir) for p in paths):
            return True, "file_op_inside_workdir"
        return False, "file_op_outside_workdir"

    if kind in SAFE_ANALYSIS_KINDS:
        paths = _extract_paths(tool_call)
        if all(is_path_inside_workdir(p, workdir) for p in paths):
            return True, "analysis_inside_workdir"
        return False, "analysis_outside_workdir"

    if kind == KIND_EXECUTE:
        command = _extract_command(tool_call)
        if command is not None and is_command_allowed(command):
            return True, "command_allowlisted"
        return False, "command_denied"

    if kind == KIND_FETCH:
        return False, "network_fetch_denied"

    return False, f"unsupported_kind:{kind}"
