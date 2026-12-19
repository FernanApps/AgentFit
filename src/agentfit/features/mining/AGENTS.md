# AGENTS.md — módulo mining

## Qué hace

Recorre el historial de git de un repositorio local y selecciona commits candidatos para
convertirlos en tareas de evaluación: excluye merges, commits sin tests, commits fuera de
rango de líneas fuente y ruido (formato, lockfiles, rutas generadas), y los ordena por
señales de prioridad (bugfix, issue enlazado, alcance acotado y recencia).

## Estado

- [x] Dominio puro (`models.py`, `filters.py`, `ports.py`) — verificado con `tests/features/mining/test_filters.py`
- [x] Lector de historial git (`data/git_history.py`) y subcomando `agentfit mine` — verificado con `tests/features/mining/test_git_history.py` y `uv run agentfit mine .`
- [x] Construcción de tareas (`domain/task_builder.py`, `data/git_patches.py`, `data/task_store.py`) con `agentfit mine --out DIR`: escribe `task.json`, `solution.patch` y `hidden_tests.patch` — verificado con `tests/features/mining/test_task_output.py` (los parches aplican con `git apply --check` sobre el commit padre)
- [x] Validación (`domain/validation.py`, `data/git_workspace.py`, `data/pytest_runner.py`) con `agentfit validate DIR --repo REPO [--runs N] [--timeout S]`: crea un worktree temporal del commit padre, aplica los tests ocultos ("antes"), luego la solución ("después"), repite `--runs` veces (3 por defecto) y rellena `fail_to_pass`/`pass_to_pass`; marca la tarea `validated` o `invalid` con motivo — verificado con `tests/features/mining/test_validate_command.py` y `test_validation.py`, y sobre una tarea real de este repo (2 F2P, 7 P2P)
- [x] Redacción de descripción sin filtrar la solución (`domain/describer.py`) e integración con `--review-descriptions` en `agentfit mine` — verificado con `tests/features/mining/test_describer.py`
- [ ] Mutation testing para detectar tareas débiles (adaptadores)
- [ ] Detección de compilación del estado inicial (categoría `build`)

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| Formato de `git log` | `%x1e%H%x1f%P%x1f%cs%x1f%s` con `--no-merges --numstat` en `data/git_history.py` | Git 2.45.1 (Windows) | 2026-12-09 |
| Defaults de filtrado | `DEFAULT_MIN_SRC_LINES = 5`, `DEFAULT_MAX_SRC_LINES = 200`, `DEFAULT_MAX_TASKS = 20` en `domain/models.py` | `PLAN.md` sección 7.1 y 9.1 | 2026-12-09 |

## Cómo se investigó o derivó

Derivado de la sección 9.1 y Semana 1 Día 2 de `PLAN.md`, siguiendo la arquitectura en capas
de `AGENTS.md` (A5) y la regla de agnosticismo al stack (B6).

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| `MINE-01` | `info` | Inicio de minería de commits |
| `MINE-02` | `info` | Minería de commits finalizada |
| `MINE-03` | `warn` | Repositorio git inválido o inaccesible |
| `MINE-04` | `error` | Fallo al consultar el historial de git |
| `MINE-05` | `warn` | Criterios de minería inválidos |
| `MINE-06` | `info` | Tarea construida y guardada |
| `MINE-07` | `warn` | Candidato descartado: no se pudo construir la tarea |
| `MINE-08` | `info` | Tarea validada |
| `MINE-09` | `info` | Tarea inválida (con `reason` en el contexto) |
| `MINE-10` | `warn` | task.json ilegible o malformado |
| `MINE-11` | `info` | Descripción sanitizada por posible filtración de la solución |
| `MINE-D01` | `debug` | Commits leídos desde git (solo desarrollo) |

## Reglas propias del módulo

- `domain/` nunca importa `subprocess`, `git` ni código de `data/` o `cli/`.
- Ninguna regla del módulo hardcodea un lenguaje específico; los patrones de test y exclusión
  siempre entran por `MiningCriteria` (para que futuros adaptadores por stack los sobrescriban).
- Toda ejecución de `git` pasa lista de argumentos sin `shell=True` y con timeout explícito.
- Los parches se manejan como `bytes` de punta a punta para no alterar saltos de línea (CRLF/LF).
- `task.json` no guarda rutas absolutas; solo el nombre del repo. Los binarios quedan fuera del parche.
- `description` es provisional (mensaje del commit, `description_source = commit_message`) y puede filtrar la solución; el describer anti-filtración queda pendiente.
- `git log` se invoca con `--no-renames` para que los paths de `numstat` sean exactos.
- El runner de pytest usa `--continue-on-collection-errors`: sin eso, un test oculto que importa código aún inexistente aborta toda la corrida "antes" y los tests previos no cuentan como pass-to-pass (verificado con una tarea real). Limitación conocida: si el error de colección está en un archivo de tests que ya existía, sus tests antiguos se clasifican como fail-to-pass.
- El parser de pytest solo confía en las líneas posteriores al último `short test summary info`, para que la salida de un test no pueda imitar resultados.
- El runner quita del entorno las variables con nombre sensible (`is_sensitive_key`) antes de ejecutar el código del repo evaluado. El aislamiento real (Docker, red restringida) llega en la Semana 3.
- Los checkouts usan `core.autocrlf=false` y `core.eol=lf` para que los parches (generados desde los blobs) apliquen igual en Windows.
- El runner de pytest vive en `data/` de esta feature; cuando exista la feature `adapters` (Semana 4) se moverá allí junto con la interfaz común.
