# AGENTS.md — módulo execution

## Qué hace

Ejecuta un agente de código sobre tareas validadas dentro de un snapshot aislado sin historial
de git (y en contenedor Docker para agentes reales), aplica límites obligatorios de tiempo,
pasos y gasto, restaura los tests ocultos tras la ejecución, califica `fail_to_pass` /
`pass_to_pass`, detecta ediciones fuera de alcance y manipulación de tests, y guarda
`run.json`, `agent.patch` y `recording.jsonl`.

## Estado

- [x] Dominio puro (`models.py`, `ports.py`, `grading.py`, `executor.py`) — verificado con `tests/features/execution/test_grading_and_parser.py`
- [x] Snapshot sin `.git` (`data/snapshot_workspace.py`) y almacenamiento (`data/run_store.py`) — verificado con `tests/features/execution/test_execution_integration.py` (agente honesto y agente tramposo)
- [x] Parser JSONL de OpenCode (`data/opencode_parser.py`) y runner Docker (`data/docker_opencode.py` + `docker/opencode-python/Dockerfile`) — verificado en corridas reales con Docker Desktop
- [x] Cliente ACP multi-agente JSON-RPC 2.0 (`domain/acp_policy.py`, `data/acp_registry.py`, `data/acp_protocol.py`, `data/acp_client.py`) con política de permisos común, grabación JSONL redactada y soporte para `opencode`, `antigravity`, `claude` y `codex` — verificado con agente ACP falso (`test_acp_policy.py`, `test_acp_client_integration.py`)
- [x] Proxy de salida con lista blanca de dominios de API del modelo (`domain/network_policy.py`, `data/egress_proxy.py`) integrado en `DockerOpenCodeRunner` (`--network model_api_only`) y registro de bloqueos (`EXEC-08`) — verificado con `test_egress_proxy.py`
- [x] Comando `agentfit doctor` (`data/doctor_probes.py`, `cli/doctor_command.py`) — verificado en vivo y con `test_doctor_command.py`

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| Eventos JSONL de OpenCode | `tool_use` (pasos) y `step_finish` (`part.cost`, `part.tokens.input/output`) en `data/opencode_parser.py` | OpenCode v2.4.1 (`--format json`) | 2026-12-11 |
| Paquete npm en sandbox | `@opencode/cli@2.4.1` en `docker/opencode-python/Dockerfile` | `npm view @opencode/cli@2.4.1` | 2026-12-11 |
| Ubicación de estado OpenCode | `~/.config/opencode` y `~/.local/share/opencode` (copiados a temp por corrida) | OpenCode v2.4.1 en Windows | 2026-12-15 |
| Handshake y modelo ACP (OpenCode) | `initialize` (`protocolVersion=1`), `session/new` (`configOptions`), `session/set_config_option` (`configId="model"`); `session/set_model` devuelve `-32601` | OpenCode v2.5.1 (`opencode acp`) | 2026-12-15 |
| Handshake y modelo ACP (Antigravity) | `initialize` (`protocolVersion=1`), `session/new` (`models`), `session/set_model` y `session/set_config_option` soportados | Antigravity ACP Server v1.5.31 (`agy acp`) | 2026-12-15 |

## Cómo se investigó o derivó

Durante la exploración inicial se verificó que OpenCode v2.4.1 ejecutaba comandos de shell y
escribía fuera del directorio incluso sin `--auto` y con reglas de denegación en config. Por
eso la ejecución real exige aislamiento por contenedor Docker (`DockerOpenCodeRunner`).

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| `EXEC-01` | `info` | Inicio de ejecución de agente |
| `EXEC-02` | `info` | Ejecución de tarea finalizada |
| `EXEC-03` | `error` | Error al preparar el workspace aislado |
| `EXEC-04` | `warn` | Tope global de gasto alcanzado |
| `EXEC-05` | `error` | Docker no disponible para ejecutar el sandbox |
| `EXEC-06` | `info/warn` | Tarea omitida por no estar validada o ser ilegible |
| `EXEC-07` | `warn` | Permiso ACP denegado por política común |
| `EXEC-08` | `warn` | Salida de red bloqueada por lista blanca |
| `EXEC-D01` | `debug` | Proceso del agente finalizado (solo desarrollo) |
| `EXEC-D02` | `debug` | Evento de sesión ACP (solo desarrollo) |

## Reglas propias del módulo

- El workspace entregado al agente se genera con `git archive` y nunca incluye `.git`.
- Los tests ocultos se restauran desde el snapshot base antes de aplicar `hidden_tests.patch`
  y correr `SuiteRunner`, impidiendo que el agente pase manipulando tests.
- Toda ejecución exige `BudgetLimits` válidos (tiempo, pasos y tope en USD).
- Las credenciales de OpenCode se copian a un directorio temporal efímero por corrida; nunca
  se montan los archivos originales del usuario en modo escritura.
