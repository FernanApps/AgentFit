"""User-facing strings and log catalog for the router feature (rules A3, A7)."""

from agentfit.core.logging import LogMessage

# CLI help and labels (Spanish)
CMD_ROUTE_HELP = "Recomienda el mejor agente/modelo según confiabilidad, costo o balance."
ARG_RUNS_DIR_HELP = "Carpeta con resultados (run.json) para calcular los perfiles de agentes."
ARG_PRIORITY_HELP = "Criterio de selección: reliability, cost o balanced (por defecto: balanced)."
ARG_CATEGORY_HELP = "Categoría de la tarea: bugfix, feature, refactor, build, migration o general."
ARG_TASK_HELP = "Descripción breve de la tarea para clasificar automáticamente su categoría."
ARG_JSON_HELP = "Imprime la recomendación en formato JSON."

ERR_NO_PROFILES = "Error: no se encontraron corridas válidas (run.json) para recomendar un agente."
ROUTE_TITLE = "Recomendación del router · prioridad: {priority} · categoría: {category}"
ROUTE_WINNER = (
    "Recomendado: {agent} / {model} (puntaje={score:.3f}, pass^k={pass_k:.2f}, USD/res={cost})"
)
ROUTE_HEADER = "Agente / Modelo                   pass^k  pass@1  USD/res.  Trampas  Puntaje"
ROUTE_SEPARATOR = "--------------------------------  ------  ------  --------  -------  -------"
NOT_APPLICABLE = "—"

# Log catalog (stable codes, never renumbered)
RTR_STARTED = LogMessage(code="RTR-01", text="Cálculo de recomendación de agente iniciado")
RTR_COMPLETED = LogMessage(code="RTR-02", text="Recomendación de agente generada")
RTR_EMPTY = LogMessage(code="RTR-03", text="Sin corridas válidas para el router")
RTR_MALFORMED_RUN = LogMessage(code="RTR-04", text="Archivo run.json malformado omitido")
