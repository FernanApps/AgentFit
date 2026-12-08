"""User-facing CLI strings and log catalog for the app startup layer (rules A3, A7)."""

from agentfit.core.logging import LogMessage

PROG_NAME = "agentfit"
CLI_DESCRIPTION = "Evalúa agentes de código sobre el historial real de tu repositorio."
VERSION_HELP = "Muestra la versión instalada y sale."
VERSION_TEMPLATE = "{prog} {version}"

APP_STARTED = LogMessage(code="APP-01", text="AgentFit iniciado")
INVALID_CONFIG_VALUE = LogMessage(
    code="APP-02",
    text="Valor de configuración inválido; se usa el valor seguro por defecto",
)
CONFIG_LOADED = LogMessage(code="APP-D01", text="Configuración cargada")
