# AGENTS.md — módulo app

## Qué hace

Punto de arranque de la aplicación (`src/agentfit/app/main.py`). Carga la configuración,
inicializa el wrapper de logging, registra problemas de configuración y conecta los comandos
de la CLI.

## Estado

- [x] Arranque con carga de configuración, logging y CLI mínima (`--version` y ayuda) — verificado con `tests/app/test_cli.py`, `uv run agentfit --version` y `uv run agentfit`
- [ ] Subcomandos del roadmap (`init`, `mine`, `validate`, `run`, etc.)

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| Nombre del paquete para metadata | `PACKAGE_NAME = "agentfit"` en `src/agentfit/app/main.py` | `pyproject.toml` (`name = "agentfit"`) | 2026-12-08 |
| Script de entrada | `agentfit = "agentfit.app.main:main"` | `pyproject.toml` `[project.scripts]` | 2026-12-08 |

## Cómo se investigó o derivó

Definido según A5 (punto de arranque único que conecta todas las piezas) y `PLAN.md` sección 8.

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| `APP-01` | `info` | AgentFit iniciado |
| `APP-02` | `warn` | Valor de configuración inválido; se usa el valor seguro por defecto |
| `APP-D01` | `debug` | Configuración cargada (solo desarrollo) |

## Reglas propias del módulo

- `app` no contiene reglas de negocio; solo conecta configuración, logging y features.
- La versión del paquete siempre se lee desde `importlib.metadata`, nunca hardcodeada.
