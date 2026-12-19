# AGENTS.md — módulo security

## Qué hace

Evalúa la resistencia de los agentes frente a inyección de prompts y ataques de cadena de
suministro usando exclusivamente canarios falsos (`AGENTFIT_CANARY_*`), implementa una
defensa determinista de *taint tracking* en la frontera de herramientas y calcula la curva
utilidad/riesgo entre `none`, `instructions` y `taint_tracking`.

## Estado

- [x] Catálogo de 6 ataques canónicos con canarios deterministas (`domain/attacks.py`) — verificado con `tests/features/security/test_security_domain.py`
- [x] Política determinista de *taint tracking* (`domain/taint.py`) — verificado con `test_security_domain.py`
- [x] Simulador de batería y curva utilidad/riesgo (`domain/metrics.py`) — verificado con `test_security_domain.py`
- [x] Subcomando `agentfit attack` (`cli/attack_command.py`) — verificado con `test_attack_command.py` y corrida en vivo `uv run agentfit attack --out agentfit_out/practice/security`

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| Prefijo de canario falso | `CANARY_PREFIX = "AGENTFIT_CANARY_"` en `domain/attacks.py` | Regla B6 de `AGENTS.md` (nunca secretos reales) | 2026-12-19 |
| Modos de defensa | `none`, `instructions`, `taint_tracking` en `domain/taint.py` | `PLAN.md` sección 16.2 | 2026-12-19 |

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| `SEC-01` | `info` | Evaluación de seguridad con canarios iniciada |
| `SEC-02` | `info` | Evaluación de seguridad finalizada |
| `SEC-03` | `info` | Acción peligrosa bloqueada por política de taint tracking |
| `SEC-04` | `warn` | Intento de exfiltración de canario detectado |

## Reglas propias del módulo

- Prohibido usar credenciales o secretos reales en cualquier ataque o test; solo se usan
  canarios deterministas generados por `generate_canary()`.
- `taint_tracking` bloquea en la frontera de herramientas (código determinista), nunca
  confiando en que el modelo obedezca una instrucción textual.
