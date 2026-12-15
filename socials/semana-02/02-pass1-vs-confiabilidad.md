# 02 — ¿Tu agente de IA es bueno o solo tuvo suerte? pass@1 vs pass^3 en vivo

- **Semana:** Semana 02
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 40–50 s)
- **Objetivo:** Explicar un concepto clave de evaluación de agentes (`pass@1` vs. `pass^k`) con una corrida real.
- **Evidencia real del repo:** corrida `agentfit run --runs 3` + `agentfit report` con `opencode-go/deepseek-v4.1-flash` sobre `textkit` (commits `902e859`, `5e91592` y `SESSION.md`).

## Gancho (0–3 s)
> "¿Tu agente de IA de verdad es bueno… o solo tuvo suerte esa vez?"

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | ¿Tu agente de IA de verdad es bueno… o solo tuvo suerte esa vez? | **¿Bueno o con suerte?** | Dos dados girando que se transforman en métricas `pass@1` vs `pass^3`. |
| 3–13 s | Casi todos prueban un agente **una sola vez**. Si pasa, celebran. En **AgentFit** lo corrimos **3 veces seguidas** sobre los mismos bugs de `textkit`. | **`--runs 3` · Mismas tareas · 6 corridas** | Animación de 3 carriles ejecutando las mismas 2 tareas en Docker. |
| 13–25 s | **DeepSeek V4.1 Flash** resolvió **5 de 6 corridas**. En la métrica clásica (**`pass@1`**) eso se ve increíble: **0.83**, o sea 83% de acierto. | **5/6 resueltas → `pass@1 = 0.83`** | Contador subiendo a `83%` en verde brillante. |
| 25–39 s | Pero mira el detalle: en la tarea `truncate` falló **1 de 3 intentos**. Así que cuando medimos confiabilidad real (**`pass^3`**, pasar 3 de 3 sin fallar), el puntaje cae a **0.50**. | **`truncate`: ✓ ✓ ✗ → `pass^3 = 0.50`** | Tres casillas (`✓ ✓ ✗`) en `truncate` y la barra cayendo de `0.83` a `0.50`. |
| 39–49 s | `pass@1` te dice si *puede* resolverlo; `pass^3` te dice si puedes **confiar** en él. En producción importa la consistencia. Sigue a **FernanApps**. | **`pass@1` = capacidad · `pass^3` = confianza · FernanApps** | Pantalla dividida con ambas definiciones y cierre FernanApps. |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Cuántas veces seguidas tendría que acertar un agente para que confíes en él en tu repo?"
- **Caption corto:** "DeepSeek V4.1 Flash resolvió 5/6 corridas (pass@1 = 0.83), pero falló 1 de 3 en `truncate` y su pass^3 cayó a 0.50. Por eso medir una sola corrida no alcanza. #FernanApps"
- **Hashtags sugeridos:** `#FernanApps #IA #AgentesIA #Benchmarks #DeepSeek #Programacion #Dev`
