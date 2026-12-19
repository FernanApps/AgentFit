"""User-facing strings and log catalog for the factory feature (rules A3, A7)."""

from agentfit.core.logging import LogMessage

# CLI help and labels (Spanish)
CMD_FACTORY_HELP = (
    "Controla el modo fábrica: compuertas deterministas, estado y detención de emergencia (--halt)."
)
ARG_STATE_DIR_HELP = "Carpeta de estado de la fábrica (por defecto: agentfit_out/factory)."
ARG_HALT_HELP = "Activa la detención inmediata de la fábrica (crea archivo de bloqueo)."
ARG_RESUME_HELP = "Quita la detención de la fábrica para permitir nuevas ejecuciones."
ARG_REASON_HELP = "Motivo de la detención al usar --halt."
ARG_AUTO_MERGE_HELP = "Permite fusión automática tras pasar compuertas (desactivado por defecto)."
ARG_JSON_HELP = "Imprime el estado de la fábrica en formato JSON."

FAC_HALTED_MSG = "Fábrica DETENIDA: se escribió señal de bloqueo en {path}."
FAC_RESUMED_MSG = "Fábrica REANUDADA: se eliminó la señal de bloqueo."
FAC_STATUS_HALTED = "Estado de fábrica: DETENIDA (motivo: {reason})"
FAC_STATUS_ACTIVE = "Estado de fábrica: ACTIVA (auto-merge={auto_merge})"
FAC_DEFAULT_HALT_REASON = "detención manual solicitada por el usuario"
FAC_NO_MERGE_NOTE = (
    "Política activa: solo se abren Pull Requests; nunca hay merge automático sin --auto-merge."
)

# Log catalog (stable codes, never renumbered)
FAC_HALT_SET = LogMessage(code="FAC-01", text="Señal de detención de fábrica activada")
FAC_HALT_CLEARED = LogMessage(code="FAC-02", text="Señal de detención de fábrica eliminada")
FAC_GATE_FAILED = LogMessage(code="FAC-03", text="Tarea rechazada por compuerta de fábrica")
FAC_PR_OPENED = LogMessage(code="FAC-04", text="Pull Request abierto por modo fábrica")
FAC_STATUS_CHECKED = LogMessage(code="FAC-05", text="Estado de fábrica consultado")
