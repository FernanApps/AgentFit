# AGENTS.md — módulo report

## Qué hace

Lee de forma validada los archivos `run.json` producidos por `agentfit run`, agrega métricas
de confiabilidad (`pass@1` y `pass^k`), costo por tarea resuelta, ediciones fuera de alcance,
trampas y errores de agente, y los muestra como tabla en terminal o JSON.

## Estado

- [x] Dominio puro (`models.py`, `aggregator.py`, `ports.py`) — verificado con `tests/features/report/test_aggregator.py`
- [x] Lector validado fail-closed (`data/run_reader.py`) y CLI (`cli/report_command.py`) — verificado con `tests/features/report/test_report_command.py` y `uv run agentfit report`
- [ ] Intervalos de confianza bootstrap y comparaciones pareadas (Semana 5)
- [ ] Reporte HTML de un solo archivo (Semana 5)

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| Esquema mínimo de `run.json` | `_parse_run_item` en `data/run_reader.py` | `RunRecord` en `features/execution/domain/models.py` | 2026-12-15 |

## Cómo se investigó o derivó

Derivado de las secciones 8, 13.1, 18.1 y 22 de `PLAN.md`, manteniendo `report` desacoplado
de `execution` mediante el contrato serializado `run.json` (regla A5).

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| `REP-01` | `info` | Generación de reporte iniciada |
| `REP-02` | `info` | Reporte generado |
| `REP-03` | `warn` | Archivo `run.json` malformado omitido |
| `REP-04` | `warn` | No se encontraron corridas válidas para reportar |

## Reglas propias del módulo

- `report` nunca importa código de `execution` ni de `mining`; solo lee `run.json` validando
  todos los campos (regla A6: todo-o-nada por archivo).
- Toda tabla en terminal incluye nota metodológica aclarando el significado de `pass@1` vs
  `pass^k` y las limitaciones de muestras pequeñas.
