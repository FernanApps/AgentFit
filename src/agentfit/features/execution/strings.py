"""User-facing strings and log catalog for the execution feature (rules A3, A7)."""

from agentfit.core.logging import LogMessage

# CLI help and labels (Spanish)
CMD_RUN_HELP = "Ejecuta un agente de código sobre tareas validadas en un entorno aislado."
ARG_TASKS_DIR_HELP = "Carpeta con tareas validadas (task.json)."
ARG_REPO_HELP = "Repositorio git original del que se minaron las tareas."
ARG_AGENT_HELP = "Agente a ejecutar (opencode | antigravity | claude | codex)."
ARG_PROTOCOL_HELP = "Protocolo de ejecución (auto | acp | legacy)."
ARG_NETWORK_HELP = "Política de red en sandbox (model_api_only | open)."
ARG_ADAPTER_HELP = "Adaptador de stack a usar: auto, python, gradle o npm (por defecto: auto)."
ARG_MODEL_HELP = "Identificador del modelo (ej. opencode/deepseek-v4.1-flash-free)."
ARG_OUT_HELP = "Carpeta donde guardar run.json, agent.patch y recording.jsonl."
ARG_RUNS_HELP = "Número de corridas por tarea."
ARG_TIMEOUT_MIN_HELP = "Tiempo máximo en minutos por corrida (tope obligatorio)."
ARG_MAX_STEPS_HELP = "Número máximo de pasos (llamadas a herramientas) por corrida."
ARG_MAX_USD_HELP = "Tope máximo de gasto estimado en USD para toda la ejecución."

ERR_INVALID_BUDGET = "Error: los topes de tiempo, pasos y costo deben ser valores válidos."
ERR_INVALID_REPO = "Error: la ruta indicada no es un repositorio git válido."
ERR_NO_VALIDATED_TASKS = "Error: no se encontraron tareas validadas (status=validated)."
ERR_DOCKER_UNAVAILABLE = (
    "Error: el entorno de ejecución del agente no está disponible "
    "(verifica Docker Desktop para opencode o la instalación de agy para antigravity)."
)
ERR_UNSUPPORTED_AGENT = "Error: agente no soportado."
RUN_HEADER = "Tarea                Agente    #  Estado          F2P  P2P  Pasos  Trampas  Seg"
RUN_SEPARATOR = "-------------------  --------  -  --------------  ---  ---  -----  -------  ---"
RUN_SUMMARY = "Corridas completadas: {total} | Resueltas: {resolved} | Salida: {out_dir}"
BUDGET_HALTED = "Ejecución detenida: se alcanzó el tope global de gasto ({spent:.4f} USD)."

CMD_DOCTOR_HELP = "Verifica instalación de git, Docker y agentes ACP disponibles."
DOCTOR_HEADER = "Componente          Estado  Detalle"
DOCTOR_SEPARATOR = "------------------  ------  ----------------------------------------"
DOCTOR_STATUS_OK = "OK"
DOCTOR_STATUS_MISSING = "FALTA"
DOCTOR_SUMMARY_READY = "Entorno listo: {ready}/{total} componentes disponibles."
DOCTOR_SUMMARY_MISSING = "Entorno incompleto: instala git y al menos un agente ACP."
DOCTOR_DETAIL_NOT_IN_PATH = "no encontrado en PATH"
DOCTOR_DETAIL_DOCKER_DOWN = "daemon detenido o inaccesible"
DOCTOR_DETAIL_IMAGE_MISSING = "falta construir {image}"
DOCTOR_DETAIL_AGENT_MISSING = "{binary} no encontrado en PATH"

# Log catalog (stable codes, never renumbered)
EXEC_STARTED = LogMessage(code="EXEC-01", text="Inicio de ejecución de agente")
EXEC_FINISHED = LogMessage(code="EXEC-02", text="Ejecución de tarea finalizada")
EXEC_WORKSPACE_ERR = LogMessage(code="EXEC-03", text="Error al preparar el workspace aislado")
EXEC_BUDGET_HALT = LogMessage(code="EXEC-04", text="Tope global de gasto alcanzado")
EXEC_DOCKER_ERR = LogMessage(code="EXEC-05", text="Docker no disponible para ejecutar el sandbox")
EXEC_TASK_SKIPPED = LogMessage(code="EXEC-06", text="Tarea omitida por no estar validada")
EXEC_ACP_PERM_DENIED = LogMessage(code="EXEC-07", text="Permiso ACP denegado por política")
EXEC_NET_BLOCKED = LogMessage(code="EXEC-08", text="Salida de red bloqueada por lista blanca")
EXEC_D_AGENT_DONE = LogMessage(code="EXEC-D01", text="Proceso del agente finalizado")
EXEC_D_ACP_EVENT = LogMessage(code="EXEC-D02", text="Evento de sesión ACP")
