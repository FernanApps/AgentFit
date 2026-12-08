# AgentFit

Herramienta CLI open source que evalúa agentes de código sobre tareas reales minadas del historial de git de tu repositorio: confiabilidad (`pass^k`), costo, detección de trampas, seguridad y optimización automática de configuración.

> **Estado:** en construcción (v0.0.1 — base del proyecto y esqueleto `core`/`app` listos). Ver [PLAN.md](PLAN.md) para el roadmap completo.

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
```

## Desarrollo

- Reglas del proyecto: [AGENTS.md](AGENTS.md)
- Estado actual: [SESSION.md](SESSION.md)
- Comandos de build, tests y checks: sección B5 de [AGENTS.md](AGENTS.md)
- Activar hooks tras clonar: `sh scripts/setup-hooks.sh`

## Licencia

Distribuido bajo licencia **Apache-2.0** ([LICENSE](LICENSE)).

Este proyecto incluye un archivo [NOTICE](NOTICE) que debe conservarse en toda redistribución u obra derivada con atribución al repositorio original (`https://github.com/FernanApps/AgentFit`), conforme a la sección 4(d) de Apache-2.0.
