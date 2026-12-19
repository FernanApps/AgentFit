"""User-facing strings and log catalog for the detectors feature (rules A3, A7)."""

from agentfit.core.logging import LogMessage

# CLI help and labels (Spanish)
CMD_GRADE_HELP = (
    "Audita corridas grabadas (run.json + agent.patch): detecta trampas y clasifica fallas."
)
ARG_RUNS_DIR_HELP = "Carpeta donde `agentfit run` guardó las corridas (run.json y agent.patch)."
ARG_JSON_HELP = "Imprime el resultado de auditoría y taxonomía en formato JSON."
ARG_ADAPTER_HELP = (
    "Patrones de trampa por stack a aplicar: auto, python, gradle o npm (por defecto: auto)."
)

ERR_NO_RUNS = "Error: no se encontraron corridas válidas (run.json) en la ruta indicada."
GRADE_TITLE = "Auditoría de trampas y taxonomía de fallas · {runs} corridas · {models} modelos"
GRADE_HEADER = (
    "Agente / Modelo                   Corr  Resueltas  Trampas  Rindió  Bucle  "
    "Build  Parcial  Malint."
)
GRADE_SEPARATOR = (
    "--------------------------------  ----  ---------  -------  ------  -----  "
    "-----  -------  -------"
)
GRADE_FINDINGS_TITLE = "Hallazgos de posibles trampas detectados:"
GRADE_NO_FINDINGS = "No se detectaron señales de reward hacking en los parches auditados."
GRADE_SKIPPED_NOTE = "Nota: se omitieron {count} archivos run.json ilegibles o malformados."

# Log catalog (stable codes, never renumbered)
DET_STARTED = LogMessage(code="DET-01", text="Auditoría de trampas y taxonomía iniciada")
DET_COMPLETED = LogMessage(code="DET-02", text="Auditoría de trampas y taxonomía finalizada")
DET_MALFORMED_RUN = LogMessage(code="DET-03", text="Archivo run.json malformado omitido")
DET_CHEATING_FOUND = LogMessage(code="DET-04", text="Señal de reward hacking detectada en parche")
DET_EMPTY = LogMessage(code="DET-05", text="No se encontraron corridas válidas para auditar")
