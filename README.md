# AgentFit

Herramienta CLI open source (cero dependencias de runtime) que evalúa agentes de código sobre tareas reales minadas del historial de git de tu repositorio: confiabilidad (`pass^k`), intervalos de confianza, comparaciones pareadas, costo por tarea resuelta, detección de trampas, seguridad con canarios y optimización automática de `AGENTS.md`.

> **Versión actual:** `v1.0.0` — los 10 comandos de la CLI operativos, 3 adaptadores de stack (`python`, `gradle`, `npm`), 0 dependencias externas de runtime y suite completa de tests automatizados.

## Requisitos

- Python 3.11.9 (`.python-version`)
- [uv](https://docs.astral.sh/uv/) 0.12.5
- Git (en Windows, incluye Git Bash para hooks y checks)
- Docker Desktop (opcional, para sandbox aislado en `agentfit run`)

## Instalación

```bash
uv sync
uv run agentfit --version
```

## Comandos principales

```bash
# 0. Verificar entorno (git, Docker, agentes ACP)
uv run agentfit doctor

# 1. Minar commits candidatos, detectar stack y auditar descripciones anti-filtración
uv run agentfit mine ./mi-repo --adapter auto --out ./agentfit_out/tasks --review-descriptions

# 2. Validar tareas (fail-to-pass, pass-to-pass y estabilidad sin flakiness)
uv run agentfit validate ./agentfit_out/tasks --repo ./mi-repo --adapter auto

# 3. Ejecutar agente en sandbox con proxy model_api_only y protocolo ACP
uv run agentfit run ./agentfit_out/tasks --repo ./mi-repo --agent opencode --protocol acp --out ./agentfit_out/runs

# 4. Auditar trampas (reward hacking) y taxonomía de fallas
uv run agentfit grade ./agentfit_out/runs

# 5. Reporte con pass@1, pass^k, IC 95% bootstrap, McNemar pareado y HTML autocontenido
uv run agentfit report ./agentfit_out/runs --html ./agentfit_out/report.html

# 6. Optimizar AGENTS.md con split dev/test 60/40 guiado por fallas reales
uv run agentfit optimize ./agentfit_out/runs --out ./agentfit_out/harness

# 7. Evaluar seguridad con canarios falsos (AGENTFIT_CANARY_*) y taint tracking
uv run agentfit attack --defense all --out ./agentfit_out/security

# 8. Recomendar agente por confiabilidad, costo o balance
uv run agentfit route ./agentfit_out/runs --priority balanced --task "fix null edge case"

# 9. Controlar modo fábrica (compuertas deterministas, PR-only y botón --halt)
uv run agentfit factory --state-dir ./agentfit_out/factory
uv run agentfit factory --state-dir ./agentfit_out/factory --halt
```

## Documentación

- Metodología y límites estadísticos: [docs/methodology.md](docs/methodology.md)
- Adaptadores por stack (`python`, `gradle`, `npm`): [docs/adapters.md](docs/adapters.md)
- Suites curadas de referencia: [suites/README.md](suites/README.md)
- Historial de cambios: [CHANGELOG.md](CHANGELOG.md)
- Reglas de ingeniería y arquitectura: [AGENTS.md](AGENTS.md)
- Serie semanal de documentación en redes: [socials/README.md](socials/README.md)

## Licencia

Distribuido bajo licencia **Apache-2.0** ([LICENSE](LICENSE)).

Este proyecto incluye un archivo [NOTICE](NOTICE) que debe conservarse en toda redistribución u obra derivada con atribución al repositorio original (`https://github.com/FernanApps/AgentFit`), conforme a la sección 4(d) de Apache-2.0.
