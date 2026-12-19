# 01 — Router inteligente: qué agente usar según tu presupuesto o confiabilidad

- **Semana:** Semanas 10–11
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 40–50 s)
- **Objetivo:** Mostrar `agentfit route` eligiendo agente por prioridad (`reliability`, `cost`, `balanced`) y penalizando trampas
- **Evidencia real del repo:** `src/agentfit/features/router/` (`router.py`, `route_command.py`) y corrida real `uv run agentfit route agentfit_out/practice/runs-go-compare --priority balanced --task "fix empty string edge case"`

## Gancho (0–3 s)
> "No necesitas usar el modelo más caro para todo: un router con tus propios datos elige el mejor para cada tarea."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Usar siempre el modelo más caro quema presupuesto; usar siempre el más barato rompe producción. | ¿Caro o barato? Depende | Balanza entre costo y confiabilidad |
| 3–15 s | Esta semana construimos `agentfit route`: lee el historial real de tu repositorio y elige el mejor par agente/modelo según tu prioridad: `reliability`, `cost` o `balanced`. | `agentfit route --priority` | Opciones `--priority reliability | cost | balanced` |
| 15–30 s | Además clasifica la tarea (`bugfix`, `build`, `refactor`, `migration`) y penaliza fuerte a cualquier agente que haya hecho trampa, aunque salga barato. | Cero premio a tramposos | Test real donde `cheater` queda penalizado pese a costar `0.01` |
| 30–42 s | Lo corrimos sobre nuestras 22 corridas reales con `--priority balanced`: recomendó `antigravity / gemini-4-neon-medium` con puntaje `1.000` y `pass^k = 1.00`. | Recomendado: puntaje `1.000` | Captura real de `uv run agentfit route` en terminal |
| 42–50 s | Decisiones de ingeniería basadas en evidencia, no en hype. 117 tests pasando en AgentFit. | 117 tests · FernanApps | Logo de FernanApps |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Hoy eliges qué modelo usar a ojo o cambias de modelo según el tipo de tarea?"
- **Caption corto:** "Estrenamos `agentfit route`: recomienda el mejor agente y modelo según confiabilidad, costo o balance usando los datos reales de tu repo."
- **Hashtags sugeridos:** `#FernanApps #IA #AgentesIA #Routing #IngenieriaDeSoftware #Python #Dev`
