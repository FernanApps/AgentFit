# AGENTS.md — módulo detectors

## Qué hace

Audita corridas grabadas (`run.json` + `agent.patch`) para detectar trampas (*reward hacking*)
con reglas generales y por stack, clasifica cada falla en la taxonomía canónica de AgentFit,
calcula calibración de jueces LLM mediante kappa de Cohen y mide la fuerza de los tests
ocultos con mutation testing agnóstico al stack sobre `solution.patch`.

## Estado

- [x] Reglas de detección de trampas (`domain/hacking_rules.py`) — verificado con `tests/features/detectors/test_hacking_and_taxonomy.py`
- [x] Taxonomía de fallas (`domain/taxonomy.py`, `domain/auditor.py`) — verificado con `test_hacking_and_taxonomy.py`
- [x] Calibración de jueces con kappa de Cohen (`domain/calibration.py`) — verificado con `test_calibration_and_mutation.py`
- [x] Generador de mutantes sobre diff y evaluador de tareas débiles (`domain/mutation.py`) — verificado con `test_calibration_and_mutation.py`
- [x] Lector fail-closed y subcomando `agentfit grade` (`data/audit_reader.py`, `cli/grade_command.py`) — verificado con `test_grade_command.py` y corrida real sobre 22 corridas en `runs-go-compare`

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| Umbral de aceptación del juez LLM | `KAPPA_ACCEPTANCE_THRESHOLD = 0.60` en `domain/calibration.py` | `PLAN.md` sección 13.4 | 2026-12-19 |
| Umbral de tarea débil por mutación | `MIN_MUTATION_SCORE = 0.60` en `domain/mutation.py` | `PLAN.md` sección 19.3 | 2026-12-19 |

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| `DET-01` | `info` | Auditoría de trampas y taxonomía iniciada |
| `DET-02` | `info` | Auditoría de trampas y taxonomía finalizada |
| `DET-03` | `warn` | Archivo `run.json` malformado omitido |
| `DET-04` | `warn` | Señal de reward hacking detectada en parche |
| `DET-05` | `warn` | No se encontraron corridas válidas para auditar |

## Reglas propias del módulo

- `detectors` nunca importa código de `execution`, `report` ni `adapters`; los marcadores
  por stack se inyectan desde `app/main.py` y los datos se leen del contrato `run.json`/`agent.patch`.
- Toda lectura de `run.json` es fail-closed (todo-o-nada por archivo).
