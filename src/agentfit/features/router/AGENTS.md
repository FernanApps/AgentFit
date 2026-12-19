# AGENTS.md — módulo router

## Qué hace

Clasifica tareas por categoría (`bugfix`, `feature`, `refactor`, `build`, `migration`,
`general`) y recomienda el mejor par `(agente, modelo)` según la prioridad elegida
(`reliability`, `cost` o `balanced`), penalizando agentes con señales de trampa.

## Estado

- [x] Clasificador determinista y motor de recomendación (`domain/router.py`) — verificado con `tests/features/router/test_router.py`
- [x] Lector fail-closed de perfiles y comando `agentfit route` (`data/profile_reader.py`, `cli/route_command.py`) — verificado con `test_router.py` y corrida real sobre `runs-go-compare`

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| `RTR-01` | `info` | Cálculo de recomendación de agente iniciado |
| `RTR-02` | `info` | Recomendación de agente generada |
| `RTR-03` | `warn` | Sin corridas válidas para el router |
| `RTR-04` | `warn` | Archivo `run.json` malformado omitido |
