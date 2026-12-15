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
- [x] Parser JSONL de OpenCode (`data/opencode_parser.py`) y runner Docker (`data/docker_opencode.py` + `docker/opencode-python/Dockerfile`) — pendiente de corrida real con Docker Desktop encendido
- [ ] Proxy de salida con lista blanca de dominios de API del modelo (Semana 3)
- [ ] Cliente ACP multi-agente (Semana 2)

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| Eventos JSONL de OpenCode | `tool_use` (pasos) y `step_finish` (`part.cost`, `part.tokens.input/output`) en `data/opencode_parser.py` | OpenCode v2.4.1 (`--format json`) | 2026-12-11 |
| Paquete npm en sandbox | `@opencode/cli@2.4.1` en `docker/opencode-python/Dockerfile` | `npm view @opencode/cli@2.4.1` | 2026-12-11 |
| Ubicación de estado OpenCode | `~/.config/opencode` y `~/.local/share/opencode` (copiados a temp por corrida) | OpenCode v2.4.1 en Windows | 2026-12-15 |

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
| `EXEC-D01` | `debug` | Proceso del agente finalizado (solo desarrollo) |

## Reglas propias del módulo

- El workspace entregado al agente se genera con `git archive` y nunca incluye `.git`.
- Los tests ocultos se restauran desde el snapshot base antes de aplicar `hidden_tests.patch`
  y correr `SuiteRunner`, impidiendo que el agente pase manipulando tests.
- Toda ejecución exige `BudgetLimits` válidos (tiempo, pasos y tope en USD).
- Las credenciales de OpenCode se copian a un directorio temporal efímero por corrida; nunca
  se montan los archivos originales del usuario en modo escritura.
