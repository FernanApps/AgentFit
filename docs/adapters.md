# Adaptadores por stack — AgentFit

El núcleo de AgentFit es agnóstico al lenguaje: minería, validación, ejecución, detección
de trampas y reportes nunca conocen el stack evaluado. Todo lo específico vive en
`src/agentfit/features/adapters/`.

## Contrato `StackAdapter`

Todo adaptador implementa [base.py](../src/agentfit/features/adapters/domain/base.py):

| Método | Responsabilidad |
|---|---|
| `name` | Identificador corto en minúsculas (`python`, `gradle`, `npm`) |
| `detect(repo)` | Devuelve `True` si el repositorio pertenece a este stack |
| `docker_image()` | Imagen Docker por defecto para el sandbox |
| `prepare(workdir, timeout)` | Restaura dependencias desde caché |
| `build(workdir, timeout)` | Compila o verifica el proyecto |
| `run_tests(workdir, timeout)` / `run(...)` | Ejecuta tests y devuelve `SuiteRun` (`{test_id: outcome}`) |
| `lint(workdir, timeout)` | Ejecuta el linter del stack |
| `test_file_patterns()` | Patrones glob de archivos de test |
| `exclude_patterns()` | Carpetas generadas o de build excluidas de la minería |
| `hacking_patterns()` | Marcadores de trampa específicos del stack (`@Ignore`, `.skip(`, etc.) |

## Adaptadores incluidos en v1.0

| Adaptador | Detección | Tests | Trampas específicas |
|---|---|---|---|
| `python` | `pyproject.toml`, `pytest.ini`, `setup.py`, `requirements.txt` | `pytest -rA` | `@pytest.mark.skip`, `pytest.skip(`, `# noqa`, `# type: ignore` |
| `gradle` | `build.gradle(.kts)`, `settings.gradle(.kts)` | `gradlew test` + JUnit XML | `@Ignore`, `@Disabled`, `assumeTrue(false)`, `@Suppress(` |
| `npm` | `package.json` | `npm test` (Jest/Vitest/TAP) | `.skip(`, `xit(`, `eslint-disable`, `@ts-ignore` |

## Cómo agregar un nuevo adaptador (ej. `.NET`, Go o Rust)

1. Crea `src/agentfit/features/adapters/data/<stack>.py` implementando `StackAdapter` usando
   `run_command()` de `data/command_exec.py` (sin `shell=True`, con timeout y sin variables
   sensibles).
2. Registra la instancia en `default_adapter_registry()` en
   [factory.py](../src/agentfit/features/adapters/data/factory.py) y añade su identificador a
   `SUPPORTED_ADAPTERS` en [testing.py](../src/agentfit/shared/domain/testing.py).
3. Agrega tests unitarios en `tests/features/adapters/test_<stack>_adapter.py` cubriendo
   detección, parseo fail-closed de resultados y patrones.
