"""Registry of ACP-compatible coding agents and their launch commands (PLAN 10.1)."""

import shutil
from dataclasses import dataclass

from agentfit.features.execution.domain.ports import SandboxUnavailableError

AGENT_OPENCODE = "opencode"
AGENT_ANTIGRAVITY = "antigravity"
AGENT_CLAUDE = "claude"
AGENT_CODEX = "codex"


@dataclass(frozen=True)
class AcpAgentSpec:
    """Launch specification for an ACP-speaking agent or adapter."""

    name: str
    binary: str
    args: tuple[str, ...]


ACP_AGENT_REGISTRY: dict[str, AcpAgentSpec] = {
    AGENT_OPENCODE: AcpAgentSpec(
        name=AGENT_OPENCODE,
        binary="opencode",
        args=("acp",),
    ),
    AGENT_ANTIGRAVITY: AcpAgentSpec(
        name=AGENT_ANTIGRAVITY,
        binary="agy",
        args=("acp", "--sandbox"),
    ),
    AGENT_CLAUDE: AcpAgentSpec(
        name=AGENT_CLAUDE,
        binary="claude-agent-acp",
        args=(),
    ),
    AGENT_CODEX: AcpAgentSpec(
        name=AGENT_CODEX,
        binary="codex-acp",
        args=(),
    ),
}

ACP_SUPPORTED_AGENTS: frozenset[str] = frozenset(ACP_AGENT_REGISTRY.keys())


def get_acp_agent_spec(agent_name: str) -> AcpAgentSpec | None:
    """Look up the ACP launch specification for an agent name."""
    return ACP_AGENT_REGISTRY.get(agent_name)


def resolve_acp_command(spec: AcpAgentSpec) -> list[str]:
    """Resolve the executable path for an ACP agent or fail closed."""
    executable = shutil.which(spec.binary)
    if executable is None:
        raise SandboxUnavailableError(f"ACP binary not found in PATH: {spec.binary}")
    return [executable, *spec.args]
