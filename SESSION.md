# SESSION.md

> Estado vivo del proyecto. Breve. Se actualiza al completar un hito. No es un diario.

## Estado actual

- Plantilla adaptada a AgentFit con licencia Apache-2.0 + `NOTICE` de atribución.
- Proyecto Python configurado con `uv` 0.12.5, Python 3.11.9 y `uv.lock` sin dependencias externas.
- Módulo `src/agentfit/core/` operativo: wrapper de logging con redacción automática, configuración con validación fail-closed, salida de CLI (`Console`) y textos comunes.
- Punto de arranque `src/agentfit/app/main.py` operativo con `--version` y ayuda en español.
- Hooks de Git (`.githooks`) activos y check `no-direct-logging.sh` configurado para Python.

## En curso

- Preparación para iniciar Semana 1 del plan (`PLAN.md`).

## Decisiones recientes

- [2026-12-08] Adoptar licencia Apache-2.0 con `NOTICE` obligatorio de atribución al repo original → `docs/decisions/0001-licencia-apache-notice.md`
- [2026-12-08] Usar Python 3.11.9 + `uv` 0.12.5 sin dependencias de runtime inicialmente y estructura progresiva por features → `docs/decisions/0002-stack-python-uv-sin-dependencias.md`

## Verificado vs. pendiente de verificar

| Ítem | Estado | Cómo se verificó |
|---|---|---|
| Entorno y lockfile (`uv sync`) | Verificado | `uv sync` generó `.venv` y `uv.lock` con Python 3.11.9 |
| Tests unitarios (`core` y `app`) | Verificado | `uv run python -m unittest discover -s tests -t .` (9 tests OK) |
| CLI (`--version` y ayuda) | Verificado | `uv run agentfit --version` y `uv run agentfit` |
| Empaquetado con licencia | Verificado | `uv build` + `tar -tf` sobre sdist verificando `LICENSE` y `NOTICE` |
| Checks del repositorio | Verificado | `CHECK_MODE=all sh scripts/checks/run-all.sh` + prueba negativa de `no-direct-logging.sh` |
| Lint / tipado (`ruff`, `mypy`) | Pendiente | Requiere aprobación explícita de dependencias (A10.3) |
| Agentes de código instalados | Pendiente | Ningún agente CLI instalado todavía para Semana 1 |

## Excepciones vigentes

- Regla A13.6 (UI gráfica y accesibilidad visual): no aplica porque AgentFit es una CLI (ver B7 de `AGENTS.md`, 2026-12-08).

## Siguiente paso

- Aprobar dependencias de desarrollo (`pytest`, `ruff`, `mypy` con versiones exactas) e instalar al menos 2 agentes de código para arrancar la Semana 1.
