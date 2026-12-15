"""User-facing strings and log catalog for the report feature (rules A3, A7)."""

from agentfit.core.logging import LogMessage

# CLI help and labels (Spanish)
CMD_REPORT_HELP = "Genera una tabla comparativa o JSON a partir de los resultados (run.json)."
ARG_RUNS_DIR_HELP = "Carpeta donde `agentfit run` guardó los archivos run.json."
ARG_JSON_HELP = "Imprime el reporte completo en formato JSON."

ERR_NO_RUNS = "Error: no se encontraron resultados válidos (run.json) en la ruta indicada."
REPORT_TITLE = "Resumen de evaluación · {tasks} tareas · {runs} corridas totales"
REPORT_HEADER = (
    "Agente / Modelo                   Corr  pass@1  pass^k  USD/res.  FueraAlc  Trampas  Err"
)
REPORT_SEPARATOR = (
    "--------------------------------  ----  ------  ------  --------  --------  -------  ---"
)
REPORT_SKIPPED_NOTE = "Nota: se omitieron {count} archivos run.json ilegibles o malformados."
REPORT_METHOD_NOTE = (
    "Nota: pass@1 = tasa por corrida; pass^k = tareas donde resolvió todas sus corridas. "
    "Con muestras pequeñas las diferencias pueden no ser estadísticamente significativas."
)
NOT_APPLICABLE = "—"

# Log catalog (stable codes, never renumbered)
REP_STARTED = LogMessage(code="REP-01", text="Generación de reporte iniciada")
REP_COMPLETED = LogMessage(code="REP-02", text="Reporte generado")
REP_MALFORMED_RUN = LogMessage(code="REP-03", text="Archivo run.json malformado omitido")
REP_EMPTY = LogMessage(code="REP-04", text="No se encontraron corridas válidas para reportar")
