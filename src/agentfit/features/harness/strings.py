"""User-facing strings and log catalog for the harness feature (rules A3, A7)."""

from agentfit.core.logging import LogMessage

# CLI help and labels (Spanish)
CMD_OPTIMIZE_HELP = (
    "Optimiza AGENTS.md con separación dev/test (60/40) guiada por la taxonomía de fallas."
)
ARG_RUNS_DIR_HELP = "Carpeta con corridas grabadas (run.json) para analizar fallas y tareas."
ARG_BASELINE_HELP = "Ruta al AGENTS.md base a optimizar (opcional; si se omite parte de vacío)."
ARG_OUT_HELP = "Carpeta donde guardar AGENTS.optimized.md y optimization_report.json."
ARG_DEV_RATIO_HELP = "Proporción de tareas para el dev set (por defecto: 0.60)."
ARG_MAX_VARIANTS_HELP = "Número máximo de variantes candidatas a generar (por defecto: 4)."
ARG_JSON_HELP = "Imprime el reporte de optimización en formato JSON."

ERR_NO_RUNS = "Error: no se encontraron corridas válidas (run.json) en la ruta indicada."
ERR_INVALID_ARGS = "Error: --dev-ratio debe estar entre 0.1 y 0.9 y --max-variants >= 1."
OPT_TITLE = "Optimización de harness · {total} tareas ({dev} dev / {test} test)"
OPT_FAILURES_HEADER = "Fallas dominantes detectadas: {summary}"
OPT_NO_FAILURES = "No se detectaron fallas en las corridas; se conserva el harness base."
OPT_VARIANTS_HEADER = "Variante                    Falla objetivo    Reglas  Estado"
OPT_VARIANTS_SEP = "--------------------------  ----------------  ------  --------------"
OPT_SAVED = "Harness optimizado guardado en: {path}"
OPT_REPORT_SAVED = "Reporte de optimización guardado en: {path}"
OPT_STATUS_SELECTED = "seleccionada"
OPT_STATUS_CANDIDATE = "candidata"
OPT_STATUS_BASELINE = "base"

# Log catalog (stable codes, never renumbered)
HARN_STARTED = LogMessage(code="HARN-01", text="Optimización de harness iniciada")
HARN_COMPLETED = LogMessage(code="HARN-02", text="Optimización de harness finalizada")
HARN_WRITTEN = LogMessage(code="HARN-03", text="AGENTS.optimized.md guardado en disco")
HARN_EMPTY = LogMessage(code="HARN-04", text="No se encontraron corridas válidas para optimizar")
HARN_MALFORMED_RUN = LogMessage(code="HARN-05", text="Archivo run.json malformado omitido")
