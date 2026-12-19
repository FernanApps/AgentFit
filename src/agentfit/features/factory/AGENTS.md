# AGENTS.md — módulo factory

## Qué hace

Implementa el modo fábrica determinista: procesa una cola de tareas pasando 5 compuertas
obligatorias (`build`, `tests`, `lint`, `scope`, `no_cheating`), abre Pull Requests sin
fusión automática por defecto y soporta detención de emergencia mediante `agentfit factory --halt`.

## Estado

- [x] Compuertas deterministas (`domain/gates.py`) — verificado con `tests/features/factory/test_factory.py`
- [x] Botón de detención por archivo de bloqueo (`domain/halt.py`, fail-closed) — verificado con `test_factory.py`
- [x] Motor de cola y métricas (`domain/queue.py`) — verificado con `test_factory.py`
- [x] Comando `agentfit factory [--halt|--resume|--auto-merge|--json]` (`cli/factory_command.py`) — verificado con `test_factory.py` y prueba en vivo

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| `FAC-01` | `info` | Señal de detención de fábrica activada |
| `FAC-02` | `info` | Señal de detención de fábrica eliminada |
| `FAC-03` | `warn` | Tarea rechazada por compuerta de fábrica |
| `FAC-04` | `info` | Pull Request abierto por modo fábrica |
| `FAC-05` | `info` | Estado de fábrica consultado |

## Reglas propias del módulo

- `auto_merge` es `False` por defecto (regla B6: nada se fusiona solo sin permiso explícito).
- Si `.agentfit.halt` existe o es ilegible, la fábrica falla cerrado y detiene la cola.
