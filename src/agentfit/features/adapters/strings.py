"""User-facing strings and log catalog for the adapters feature (rules A3, A7)."""

from agentfit.core.logging import LogMessage

# CLI help and errors (Spanish)
ARG_ADAPTER_HELP = "Adaptador de stack a usar: auto, python, gradle o npm (por defecto: auto)."
ERR_UNKNOWN_ADAPTER = "Error: adaptador no soportado: {adapter}. Opciones válidas: {supported}."

# Log catalog (stable codes, never renumbered)
ADAPTER_DETECTED = LogMessage(code="ADPT-01", text="Adaptador de stack detectado automáticamente")
ADAPTER_SELECTED = LogMessage(code="ADPT-02", text="Adaptador de stack seleccionado")
ADAPTER_FALLBACK = LogMessage(
    code="ADPT-03", text="No se detectó stack específico; se usa adaptador por defecto"
)
ADAPTER_CMD_FAILED = LogMessage(code="ADPT-04", text="Comando del adaptador falló o expiró")
