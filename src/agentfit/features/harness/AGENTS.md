# AGENTS.md — módulo harness

## Qué hace

Optimiza la configuración del agente (`AGENTS.md`) con datos reales de evaluación: divide las
tareas en dev (60%) y test (40%) para evitar sobreajuste, genera variantes guiadas por la
taxonomía de fallas observadas, selecciona mejoras con significancia pareada en dev y valida
una sola vez en test, generando `AGENTS.optimized.md` y `optimization_report.json`.

## Estado

- [x] Separación determinista dev/test 60/40 (`domain/split.py`) — verificado con `tests/features/harness/test_split_and_variants.py`
- [x] Generador de variantes guiado por taxonomía (`domain/variants.py`) — verificado con `test_split_and_variants.py`
- [x] Bucle determinista de optimización con selección pareada y validación única en test (`domain/optimizer.py`) — verificado con `tests/features/harness/test_optimizer.py`
- [x] Lector fail-closed, escritor de `AGENTS.optimized.md` y comando `agentfit optimize` (`data/store.py`, `cli/optimize_command.py`) — verificado con `test_optimize_command.py` y corrida real sobre `runs-go-compare`

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| Proporción dev/test | `DEFAULT_DEV_RATIO = 0.60` en `domain/split.py` | `PLAN.md` sección 15.2 | 2026-12-19 |
| Umbral de significancia pareada | `DEFAULT_SIGNIFICANCE_ALPHA = 0.05` en `domain/optimizer.py` | `PLAN.md` sección 15.3 | 2026-12-19 |

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| `HARN-01` | `info` | Optimización de harness iniciada |
| `HARN-02` | `info` | Optimización de harness finalizada |
| `HARN-03` | `info` | `AGENTS.optimized.md` guardado en disco |
| `HARN-04` | `warn` | No se encontraron corridas válidas para optimizar |
| `HARN-05` | `warn` | Archivo `run.json` malformado omitido |

## Reglas propias del módulo

- `harness` nunca importa código de `execution`, `report` ni `detectors`; lee `run.json`
  validado de forma independiente (regla A5).
- La validación en `test_tasks` se ejecuta como máximo una vez por optimización (baseline y
  ganadora) para evitar sobreajuste del harness.
