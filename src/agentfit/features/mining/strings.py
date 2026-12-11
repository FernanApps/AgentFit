"""User-facing strings and log catalog for the mining feature (rules A3, A7)."""

from agentfit.core.logging import LogMessage

# CLI help and labels (Spanish)
CMD_MINE_HELP = "Mina commits candidatos desde el historial de un repositorio git."
ARG_REPO_HELP = "Ruta al repositorio git a analizar (por defecto: directorio actual)."
ARG_MAX_TASKS_HELP = "Número máximo de commits candidatos a mostrar."
ARG_SINCE_HELP = "Fecha mínima de los commits en formato YYYY-MM-DD."
ARG_MIN_LINES_HELP = "Mínimo de líneas de código fuente cambiadas."
ARG_MAX_LINES_HELP = "Máximo de líneas de código fuente cambiadas."
ARG_JSON_HELP = "Imprime los resultados en formato JSON."
ARG_OUT_HELP = "Carpeta donde guardar una tarea (task.json + parches) por cada candidato."

EMPTY_RESULTS = "No se encontraron commits candidatos con los criterios actuales."
HEADER_SUMMARY = "Candidatos encontrados: {count} (mostrando top {shown})"
TABLE_HEADER = "SHA      Fecha       Pts  Src+Test  Archivos  Asunto"
TABLE_SEPARATOR = "-------  ----------  ---  --------  --------  ------"
ERR_INVALID_REPO = "Error: la ruta indicada no es un repositorio git válido."
ERR_INVALID_CRITERIA = "Error: los criterios de minería no son válidos."
ERR_GIT_FAILED = "Error: no se pudo leer el historial de git."
TASKS_SAVED = "Tareas guardadas: {count} de {total} en {path}"

# Log catalog (stable codes, never renumbered)
MINE_STARTED = LogMessage(code="MINE-01", text="Inicio de minería de commits")
MINE_COMPLETED = LogMessage(code="MINE-02", text="Minería de commits finalizada")
MINE_INVALID_REPO = LogMessage(code="MINE-03", text="Repositorio git inválido o inaccesible")
MINE_GIT_FAILED = LogMessage(code="MINE-04", text="Fallo al consultar el historial de git")
MINE_INVALID_CRITERIA = LogMessage(code="MINE-05", text="Criterios de minería inválidos")
MINE_TASK_SAVED = LogMessage(code="MINE-06", text="Tarea construida y guardada")
MINE_TASK_SKIPPED = LogMessage(
    code="MINE-07", text="Candidato descartado: no se pudo construir la tarea"
)
MINE_D_COMMITS_READ = LogMessage(code="MINE-D01", text="Commits leídos desde git")
