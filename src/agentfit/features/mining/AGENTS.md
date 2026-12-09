# AGENTS.md — módulo mining

## Qué hace

Recorre el historial de git de un repositorio local y selecciona commits candidatos para
convertirlos en tareas de evaluación: excluye merges, commits sin tests, commits fuera de
rango de líneas fuente y ruido (formato, lockfiles, rutas generadas), y los ordena por
señales de prioridad (bugfix, issue enlazado, alcance acotado y recencia).

## Estado

- [x] Dominio puro (`models.py`, `filters.py`, `ports.py`) — verificado con `tests/features/mining/test_filters.py`
- [x] Lector de historial git (`data/git_history.py`) y subcomando `agentfit mine` — verificado con `tests/features/mining/test_git_history.py` y `uv run agentfit mine .`
- [ ] Construcción de tareas (`task_builder.py`: estado inicial, tests ocultos y `solution.patch`)
- [ ] Validación (`validator.py`: fail-to-pass, pass-to-pass y estabilidad/flakiness)
- [ ] Redacción de descripción sin filtrar la solución (`describer.py`)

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
| `MINE-D01` | `debug` | Commits leídos desde git (solo desarrollo) |

## Reglas propias del módulo

- `domain/` nunca importa `subprocess`, `git` ni código de `data/` o `cli/`.
- Ninguna regla del módulo hardcodea un lenguaje específico; los patrones de test y exclusión
  siempre entran por `MiningCriteria` (para que futuros adaptadores por stack los sobrescriban).
- Toda ejecución de `git` pasa lista de argumentos sin `shell=True` y con timeout explícito.
