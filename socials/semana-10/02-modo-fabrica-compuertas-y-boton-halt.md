# 02 — Modo fábrica con agentes de IA: 5 compuertas, cero merge automático y botón `--halt`

- **Semana:** Semanas 10–11
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Explicar cómo diseñar una "fábrica de código" segura y determinista con agentes
- **Evidencia real del repo:** `src/agentfit/features/factory/` (`gates.py`, `halt.py`, `queue.py`, `factory_command.py`), `tests/features/factory/test_factory.py` y prueba en vivo `uv run agentfit factory`

## Gancho (0–3 s)
> "Dejar que un agente de IA haga merge solo a `main` es pedir un desastre. Así diseñamos el modo fábrica seguro."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Si pones agentes a resolver una cola de issues en automático, necesitas frenos de acero, no fe ciega. | Automatización con frenos | Diagrama de cola de tareas pasando por compuertas |
| 3–16 s | En `agentfit factory` cada tarea tiene que pasar 5 compuertas deterministas: compilación, tests, lint, alcance permitido y cero trampas. Si falla una, se detiene y pide humano. | 5 compuertas obligatorias | Checks: `build` → `tests` → `lint` → `scope` → `no_cheating` |
| 16–30 s | Regla de oro: aunque pase todo, la fábrica solo abre Pull Requests. El `auto-merge` viene apagado por defecto y jamás fusiona sin permiso explícito. | Solo PRs · `auto-merge = no` | Consola real: `Estado de fábrica: ACTIVA (auto-merge=no)` |
| 30–43 s | Y si algo raro pasa en medio de una cola, corres `agentfit factory --halt`: crea un bloqueo fail-closed que frena el resto de tareas al instante. | Botón de pánico: `--halt` | Terminal ejecutando `agentfit factory --halt` y frenando `t3` |
| 43–52 s | Ya solo falta la Semana 12: suites curadas de referencia y documentación final para la v1.0. | Próximo: v1.0 (Semana 12) | Logo de FernanApps |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Con qué compuertas mínimas le dejarías a un agente abrir Pull Requests en tu repo de trabajo?"
- **Caption corto:** "Construimos `agentfit factory`: 5 compuertas deterministas, cero merge automático por defecto y botón de detención `--halt`. Solo falta Semana 12 para v1.0."
- **Hashtags sugeridos:** `#FernanApps #DevOps #IA #AgentesIA #PullRequests #CleanCode #Dev`
