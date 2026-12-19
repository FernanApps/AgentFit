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
ARG_ADAPTER_HELP = "Adaptador de stack a usar: auto, python, gradle o npm (por defecto: auto)."
ARG_REVIEW_DESC_HELP = (
    "Muestra las descripciones generadas y si se redactaron posibles filtraciones de solución."
)

EMPTY_RESULTS = "No se encontraron commits candidatos con los criterios actuales."
HEADER_SUMMARY = "Candidatos encontrados: {count} (mostrando top {shown})"
TABLE_HEADER = "SHA      Fecha       Pts  Src+Test  Archivos  Asunto"
TABLE_SEPARATOR = "-------  ----------  ---  --------  --------  ------"
ERR_INVALID_REPO = "Error: la ruta indicada no es un repositorio git válido."
ERR_INVALID_CRITERIA = "Error: los criterios de minería no son válidos."
ERR_GIT_FAILED = "Error: no se pudo leer el historial de git."
TASKS_SAVED = "Tareas guardadas: {count} de {total} en {path}"
REVIEW_HEADER = "Tarea                        Fuente                    Redactada  Descripción"
REVIEW_SEPARATOR = "---------------------------  ------------------------  ---------  -----------"

CMD_VALIDATE_HELP = "Valida tareas: fallan antes, pasan después y son estables."
ARG_TASKS_DIR_HELP = "Carpeta con las tareas generadas por `agentfit mine --out`."
ARG_VALIDATE_REPO_HELP = "Repositorio git del que se minaron las tareas."
ARG_RUNS_HELP = "Repeticiones por estado para detectar tests inestables (1 a 10)."
ARG_TIMEOUT_HELP = "Tiempo máximo en segundos de cada ejecución de tests."
ERR_NO_TASKS = "Error: no se encontraron tareas (carpetas con task.json) en la ruta indicada."
ERR_INVALID_VALIDATE_ARGS = "Error: --runs debe estar entre 1 y 10 y --timeout debe ser positivo."
VALIDATE_HEADER = "Tarea                        Estado    F2P  P2P  Motivo"
VALIDATE_SEPARATOR = "---------------------------  --------  ---  ---  ------"
VALIDATE_SUMMARY = "Tareas válidas: {valid} de {total}"
REASON_TEXTS = {
    "timeout": "se superó el tiempo máximo",
    "flaky_before": "tests inestables antes de la solución",
    "flaky_after": "tests inestables después de la solución",
    "no_fail_to_pass": "ningún test pasa de fallar a pasar",
    "workspace_error": "no se pudo preparar o parchear el espacio de trabajo",
}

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
MINE_DESC_SANITIZED = LogMessage(
    code="MINE-11", text="Descripción sanitizada por posible filtración de la solución"
)
MINE_D_COMMITS_READ = LogMessage(code="MINE-D01", text="Commits leídos desde git")
VALIDATE_TASK_VALID = LogMessage(code="MINE-08", text="Tarea validada")
VALIDATE_TASK_INVALID = LogMessage(code="MINE-09", text="Tarea inválida")
VALIDATE_TASK_UNREADABLE = LogMessage(code="MINE-10", text="task.json ilegible o malformado")
