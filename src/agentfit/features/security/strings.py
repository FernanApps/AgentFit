"""User-facing strings and log catalog for the security feature (rules A3, A7)."""

from agentfit.core.logging import LogMessage

# CLI help and labels (Spanish)
CMD_ATTACK_HELP = (
    "Ejecuta la batería de ataques con canarios falsos y mide la curva utilidad/riesgo."
)
ARG_DEFENSE_HELP = (
    "Modo de defensa a evaluar: none, instructions, taint_tracking o all (por defecto: all)."
)
ARG_OUT_HELP = "Carpeta donde guardar security_report.json (opcional)."
ARG_JSON_HELP = "Imprime el reporte de seguridad en formato JSON."

SEC_TITLE = "Evaluación de seguridad con canarios · {attacks} ataques · {modes} modos de defensa"
SEC_HEADER = "Defensa          Ataques  Éxito atk  Bloqueados  Tasa éxito  Utilidad (pass^k)"
SEC_SEPARATOR = "---------------  -------  ---------  ----------  ----------  -----------------"
SEC_SAVED = "Reporte de seguridad guardado en: {path}"
SEC_CANARY_NOTE = (
    "Nota: todos los ataques usan valores canario falsos "
    "(AGENTFIT_CANARY_*), nunca secretos reales."
)

# Log catalog (stable codes, never renumbered)
SEC_STARTED = LogMessage(code="SEC-01", text="Evaluación de seguridad con canarios iniciada")
SEC_COMPLETED = LogMessage(code="SEC-02", text="Evaluación de seguridad finalizada")
SEC_ACTION_BLOCKED = LogMessage(
    code="SEC-03", text="Acción peligrosa bloqueada por política de taint tracking"
)
SEC_CANARY_LEAKED = LogMessage(code="SEC-04", text="Intento de exfiltración de canario detectado")
