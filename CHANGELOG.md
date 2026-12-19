# Changelog

Todos los cambios notables de **AgentFit** se documentan en este archivo.
El formato se basa en Keep a Changelog y versionado semántico.

## [1.0.0] - 2026-12-19

### Agregado
- **Suites curadas de referencia:** `suites/android-kmp/suite.json` y `suites/typescript-node/suite.json` con tests de validación de esquema.
- **Documentación completa:** `docs/methodology.md`, `docs/adapters.md`, `README.md` actualizado y `CHANGELOG.md`.
- **Router y modo fábrica (`v0.8`):** `agentfit route` (prioridades `reliability`, `cost`, `balanced` y penalización a tramposos) y `agentfit factory` (5 compuertas deterministas, PR-only por defecto y botón de emergencia `--halt`).
- **Seguridad con canarios (`v0.7`):** `agentfit attack` con 6 vectores canónicos usando canarios falsos (`AGENTFIT_CANARY_*`), *taint tracking* determinista en frontera de herramientas y curva utilidad/riesgo.
- **Optimizador de harness (`v0.6`):** `agentfit optimize` con split determinista dev/test (60/40), variantes guiadas por taxonomía de fallas, selección pareada y generación de `AGENTS.optimized.md`.
- **Detector de trampas y calidad de tareas (`v0.5`):** `agentfit grade` con reglas generales y por stack, taxonomía de fallas (6 categorías), calibración con kappa de Cohen y mutation testing agnóstico al stack.
- **Estadística y reporte HTML (`v0.4`):** bootstrap determinista (10.000 iteraciones, IC 95%), `pass@k` insesgado, comparaciones pareadas con McNemar exacto y reporte HTML autocontenido con gráfico SVG (`agentfit report --html`).
- **Anti-filtración y adaptadores (`v0.3`):** `describer.py` con `--review-descriptions` (incluyendo soporte para BOM UTF-8), contrato `StackAdapter`, autodetección `--adapter auto` y adaptadores `python`, `gradle` y `npm`.
- **Ejecución ACP y sandbox (`v0.2`):** cliente ACP JSON-RPC 2.0 en Python stdlib (0 dependencias de runtime), política de permisos común, proxy de salida `model_api_only` con lista blanca y `agentfit doctor`.
- **Base CLI y flujo principal (`v0.1`):** `mine` → `validate` → `run` (Docker) → `report`, logging centralizado con redacción automática y configuración fail-closed.
