# AgentFit

Herramienta CLI open source que evalúa agentes de código sobre tareas reales minadas del historial de git de tu repositorio: confiabilidad (`pass^k`), costo, detección de trampas, seguridad y optimización automática de configuración.

> **Estado:** v0.1 en desarrollo — flujo completo operativo (`mine` → `validate` → `run` en Docker → `report`). Ver [PLAN.md](PLAN.md) para el roadmap completo.

## Requisitos

- Python 3.11.9 (`.python-version`)
- [uv](https://docs.astral.sh/uv/) 0.12.5
- Git (en Windows, incluye Git Bash para ejecutar los hooks y checks)

## Instalación

```bash
uv sync
```

## Uso

```bash
uv run agentfit --help
uv run agentfit --version

# 1. Minar commits candidatos y generar tareas (task.json + parches)
uv run agentfit mine ./mi-repo --out ./agentfit_out/tasks

# 2. Validar tareas (fail-to-pass, pass-to-pass y estabilidad con pytest)
uv run agentfit validate ./agentfit_out/tasks --repo ./mi-repo

# 3. Ejecutar agente en sandbox Docker y calificar tras restaurar tests ocultos
uv run agentfit run ./agentfit_out/tasks --repo ./mi-repo --agent opencode --out ./agentfit_out/runs

# 4. Generar tabla resumen (pass@1, pass^k, costo, alcance y trampas) o JSON
uv run agentfit report ./agentfit_out/runs
```

## Desarrollo

- Reglas del proyecto: [AGENTS.md](AGENTS.md)
- Estado actual: [SESSION.md](SESSION.md)
- Comandos de build, tests y checks: sección B5 de [AGENTS.md](AGENTS.md)
- Activar hooks tras clonar: `sh scripts/setup-hooks.sh`

## Licencia

Distribuido bajo licencia **Apache-2.0** ([LICENSE](LICENSE)).

Este proyecto incluye un archivo [NOTICE](NOTICE) que debe conservarse en toda redistribución u obra derivada con atribución al repositorio original (`https://github.com/FernanApps/AgentFit`), conforme a la sección 4(d) de Apache-2.0.
