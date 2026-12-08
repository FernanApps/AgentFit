# 0002 — Stack Python con uv, cero dependencias iniciales y arquitectura progresiva por features

- **Fecha:** 2026-12-08
- **Estado:** aceptada

## Contexto

El proyecto arranca desde la plantilla base siguiendo las reglas A5 (arquitectura en capas),
A8 (versiones exactas y lockfile) y A10.3 (no agregar dependencias sin aprobación explícita).
El entorno local cuenta con Python 3.11.9 y `uv` 0.12.5.

## Decisión

1. **Python y `uv`:** fijar el entorno de desarrollo en `3.11.9` mediante `.python-version` y gestionar el entorno y `uv.lock` con `uv` 0.12.5 usando `uv_build==0.12.5` como backend exacto. Declarar `requires-python = ">=3.11"` en `pyproject.toml` para no bloquear futuros usuarios de PyPI con otro parche de Python 3.11+.
2. **Cero dependencias iniciales:** construir la CLI inicial con `argparse` y los tests con `unittest` de la librería estándar. Las herramientas de desarrollo (`pytest`, `ruff`, `mypy`) y `PyYAML` quedan como propuesta pendiente de aprobación.
3. **Estructura progresiva por features:** usar layout `src/agentfit/` con `core/` (infraestructura compartida), `app/` (punto de arranque) y `features/<feature>/{domain,data,cli}` creados solo cuando se implemente cada módulo del plan (`mining`, `execution`, `recorder`, `grading`, `stats`, `detectors`, `harness`, `security`, `router`, `factory`, `report`, `adapters`).

## Alternativas descartadas

- **Exigir `requires-python == 3.11.9` en `pyproject.toml`:** impediría instalar AgentFit en cualquier máquina con Python 3.11.10, 3.12 o superior.
- **Instalar `typer`, `rich`, `pytest`, `ruff` desde el inicio sin permiso:** violaría la regla A10.3 y agregaría dependencias antes de necesitarlas.
- **Crear todas las carpetas vacías de `PLAN.md` desde el día 1:** genera ruido y archivos vacíos sin responsabilidad real.

## Consecuencias

- Se gana arranque reproducible, cero superficie de cadena de suministro inicial y separación clara entre `core`, `app` y las futuras features del plan.
- Cada módulo listado en `PLAN.md` sección 6 se mapeará como una feature en `src/agentfit/features/<modulo>/` respetando las fronteras de A5 (`domain` sin dependencias externas; `data` y `cli` dependen de `domain`).
