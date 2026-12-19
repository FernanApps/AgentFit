# AGENTS.md — módulo adapters

## Qué hace

Aísla todo lo específico de cada stack tecnológico (detección de repositorio, preparación
de dependencias, compilación, ejecución de tests, lint, patrones de archivos de test,
exclusiones de minería y patrones de trampa) detrás del contrato común `StackAdapter`.
Ningún otro módulo de AgentFit conoce el lenguaje del repositorio evaluado.

## Estado

- [x] Contrato `StackAdapter`, modelos y `AdapterRegistry` (`domain/base.py`, `domain/models.py`, `domain/registry.py`) — verificado con `tests/features/adapters/test_registry.py`
- [x] Ejecutor seguro de comandos sin `shell=True` y con variables sensibles filtradas (`data/command_exec.py`)
- [x] Adaptador Python / pytest (`data/python_pytest.py`) — verificado con `tests/features/adapters/test_python_adapter.py`
- [x] Adaptador Gradle (`data/gradle.py`) con parser JUnit XML fail-closed — verificado con `tests/features/adapters/test_gradle_adapter.py`
- [x] Adaptador npm / TypeScript / Node (`data/npm.py`) con parser Jest/Vitest y TAP — verificado con `tests/features/adapters/test_npm_adapter.py`
- [x] Integración en `app/main.py` con `--adapter auto|python|gradle|npm` en `mine`, `validate` y `run`
- [ ] Mutation testing por adaptador (PIT para Gradle, Stryker para npm) — previsto en Semana 6

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| Orden de autodetección | `GradleAdapter` → `NpmAdapter` → `PythonPytestAdapter` en `data/factory.py` | `tests/features/adapters/test_registry.py` | 2026-12-19 |
| Reportes JUnit Gradle | `**/build/test-results/**/TEST-*.xml` en `data/gradle.py` | Formato estándar JUnit XML de Gradle | 2026-12-19 |
| Salida npm/Jest/Vitest/TAP | Checkmarks Unicode + códigos ANSI + TAP 13 en `data/npm.py` | `tests/features/adapters/test_npm_adapter.py` | 2026-12-19 |

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| `ADPT-01` | `info` | Adaptador de stack detectado automáticamente |
| `ADPT-02` | `info` | Adaptador de stack seleccionado explícitamente |
| `ADPT-03` | `info` | No se detectó stack específico; se usa adaptador por defecto |
| `ADPT-04` | `warn` | Comando del adaptador falló o expiró |

## Reglas propias del módulo

- `domain/` nunca importa `subprocess` ni código de `data/`.
- Ninguna otra feature importa `features/adapters/`; el wiring ocurre exclusivamente en `app/main.py` usando `SuiteRunner` y los patrones pasados por parámetro.
- Todo comando externo corre sin `shell=True`, con timeout explícito y sin variables de entorno sensibles (`is_sensitive_key`).
- Los parsers (JUnit XML, `package.json`) fallan cerrado devolviendo diccionario vacío ante entrada malformada.
