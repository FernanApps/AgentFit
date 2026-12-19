"""User-facing strings and log catalog for the report feature (rules A3, A7)."""

from agentfit.core.logging import LogMessage

# CLI help and labels (Spanish)
CMD_REPORT_HELP = (
    "Genera una tabla comparativa, JSON o reporte HTML desde los resultados (run.json)."
)
ARG_RUNS_DIR_HELP = "Carpeta donde `agentfit run` guardó los archivos run.json."
ARG_JSON_HELP = "Imprime el reporte completo en formato JSON."
ARG_HTML_HELP = "Ruta de salida para generar un reporte HTML en un solo archivo."

ERR_NO_RUNS = "Error: no se encontraron resultados válidos (run.json) en la ruta indicada."
REPORT_TITLE = "Resumen de evaluación · {tasks} tareas · {runs} corridas totales"
REPORT_HEADER = (
    "Agente / Modelo                   Corr  pass@1  pass^k  IC 95% pass^k  "
    "USD/res.  FueraAlc  Trampas  Err"
)
REPORT_SEPARATOR = (
    "--------------------------------  ----  ------  ------  -------------  "
    "--------  --------  -------  ---"
)
PAIRED_SECTION_TITLE = "Comparaciones pareadas (solo tareas compartidas):"
PAIRED_HEADER = (
    "Par A vs Par B                                   Tareas  A/B  "
    "Δ pass^k  IC 95% Δ       p-McNemar  Veredicto"
)
PAIRED_SEPARATOR = (
    "-----------------------------------------------  ------  ---  "
    "--------  -------------  ---------  --------------"
)
VERDICT_SIGNIFICANT = "significativo"
VERDICT_INCONCLUSIVE = "no concluyente"
INCONSISTENT_BADGE = "inconsistente"
HTML_SAVED = "Reporte HTML guardado en: {path}"
REPORT_SKIPPED_NOTE = "Nota: se omitieron {count} archivos run.json ilegibles o malformados."
REPORT_METHOD_NOTE = (
    "Nota: pass@1 = tasa por corrida; pass^k = tareas donde resolvió todas sus corridas "
    "(IC 95% bootstrap sobre tareas). Diferencias con intervalos superpuestos o p >= 0.05 "
    "no son estadísticamente concluyentes."
)
NOT_APPLICABLE = "—"

# HTML report headings and labels (Spanish)
HTML_DOC_TITLE = "AgentFit — Reporte de evaluación"
HTML_SUBTITLE = "{tasks} tareas evaluadas · {runs} corridas totales · {models} modelos/agentes"
HTML_CHART_TITLE = "Confiabilidad: pass@1 vs. pass^k (con IC 95%)"
HTML_TABLE_TITLE = "Ranking general por agente y modelo"
HTML_PAIRED_TITLE = "Comparaciones pareadas (tareas compartidas)"
HTML_COL_AGENT = "Agente / Modelo"
HTML_COL_RUNS = "Corridas"
HTML_COL_PASS1 = "pass@1"
HTML_COL_PASSK = "pass@k"
HTML_COL_PASS_ALL_K = "pass^k"
HTML_COL_CI = "IC 95% pass^k"
HTML_COL_COST = "USD/resuelta"
HTML_COL_DURATION = "Duración media"
HTML_COL_STEPS = "Pasos medios"
HTML_COL_SCOPE = "Fuera alcance"
HTML_COL_CHEATING = "Trampas"
HTML_COL_ERRORS = "Errores"
HTML_COL_PAIR = "Par comparado"
HTML_COL_SHARED = "Tareas compartidas"
HTML_COL_WINS = "Victorias A / B"
HTML_COL_DIFF = "Δ pass^k"
HTML_COL_CI_DIFF = "IC 95% Δ"
HTML_COL_PVAL = "p-valor McNemar"
HTML_COL_VERDICT = "Veredicto"
HTML_LEGEND_PASS1 = "pass@1"
HTML_LEGEND_PASS_ALL_K = "pass^k (IC 95%)"

# Log catalog (stable codes, never renumbered)
REP_STARTED = LogMessage(code="REP-01", text="Generación de reporte iniciada")
REP_COMPLETED = LogMessage(code="REP-02", text="Reporte generado")
REP_MALFORMED_RUN = LogMessage(code="REP-03", text="Archivo run.json malformado omitido")
REP_EMPTY = LogMessage(code="REP-04", text="No se encontraron corridas válidas para reportar")
REP_HTML_WRITTEN = LogMessage(code="REP-05", text="Reporte HTML generado en disco")
