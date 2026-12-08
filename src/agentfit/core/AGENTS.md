# AGENTS.md — módulo core

## Qué hace

Provee la infraestructura compartida sin reglas de negocio: wrapper centralizado de logging
con redacción automática (`logging/`), carga y validación fail-closed de configuración
(`config.py`), salida centralizada al usuario (`output/`) y textos comunes (`strings.py`).

## Estado

- [x] Wrapper de logging (`LogLevel`, `LogMessage`, `LogEntry`, `StderrSink`, `MemorySink`, redacción automática) — verificado con `tests/core/test_logging.py`
- [x] Configuración por variables de entorno con validación fail-closed — verificado con `tests/core/test_config.py`
- [x] Módulo `Console` para salida CLI separada del logging — verificado con `tests/app/test_cli.py`
- [ ] Destino de archivo o JSONL para logs (cuando se necesite en futuras semanas)

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| Claves sensibles redactadas | `SENSITIVE_KEY_FRAGMENTS` en `src/agentfit/core/logging/redaction.py` | Regla A7 y `docs/logging.md` | 2026-12-08 |
| Variables de entorno de configuración | `AGENTFIT_ENV`, `AGENTFIT_LOG_LEVEL` en `src/agentfit/core/config.py` | `.env.example` | 2026-12-08 |

## Cómo se investigó o derivó

Diseñado directamente a partir de las reglas A2, A3, A5, A6 y A7 de `AGENTS.md` y la guía
`docs/logging.md`.

## Mensajes de log del módulo

El módulo `core` no define mensajes de log propios; expone el mecanismo para que los demás
módulos definan sus catálogos.

## Reglas propias del módulo

- `core` nunca importa módulos de `app` ni de `features/`.
- `src/agentfit/core/logging/` y `src/agentfit/core/output/` son los únicos lugares del
  proyecto exentos en `scripts/checks/no-direct-logging.sh`.
