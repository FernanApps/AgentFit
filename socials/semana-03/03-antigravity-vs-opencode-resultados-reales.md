# 03 — Antigravity 4/4 vs OpenCode: resultados reales + `agentfit doctor`

- **Semana:** Semana 03
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Compartir resultados reales de la comparativa Antigravity vs. OpenCode y mostrar `agentfit doctor`
- **Evidencia real del repo:** `SESSION.md` (comparativa en `textkit`, `--runs 2`: `gemini-4-neon-medium` 4/4 `pass@1=1.00`/`pass^2=1.00` en 61–118 s vs. `gemini-4-carbon-medium` 2/4 `0.50`/`0.50` en 60–181 s) y commit `cdde84d` (`agentfit doctor`, `test_doctor_command.py`)

## Gancho (0–3 s)
> "Pusimos a competir Antigravity contra 4 modelos de OpenCode en el mismo repo... y uno sacó 4 de 4 perfecto."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Pusimos a competir Antigravity contra 4 modelos de OpenCode sobre exactamente las mismas tareas reales de git. | Antigravity vs OpenCode | Tabla animada comparando modelos |
| 3–16 s | El resultado con 2 repeticiones por tarea: `gemini-4-neon-medium` logró 4 de 4 — `pass@1` de 1.00 y `pass^2` de 1.00 — mientras `gemini-4-carbon-medium` quedó en 2 de 4. | Neon: 4/4 (1.00 / 1.00) · Carbon: 2/4 | Barras comparando `pass@1` y `pass^2` con tiempos reales (61–118 s) |
| 16–28 s | Frente a los modelos Flash de OpenCode (`deepseek-v4.1-flash` y `glm-5.3-flash`), Neon fue más lento, pero mucho más consistente en todas las repeticiones. | Velocidad vs Consistencia | Gráfico simple: Flash (14–39 s, 0.50 `pass^2`) vs Neon (61–118 s, 1.00 `pass^2`) |
| 28–42 s | Y antes de lanzar cualquier corrida, agregamos `agentfit doctor`: en un segundo revisa si tienes git, Docker, la imagen sandbox y tus agentes ACP listos. | `agentfit doctor` | Captura/animación de la tabla de `uv run agentfit doctor` |
| 42–52 s | Así no pierdes tiempo ni dinero descubriendo a mitad del benchmark que faltaba una herramienta. Todo open source en FernanApps. | Cero sorpresas antes de correr | Logo de FernanApps + invitación a seguir la serie |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Prefieres un modelo súper rápido que acierta 3 de 4 o uno más lento que te da 4 de 4 consistente?"
- **Caption corto:** "Resultados reales en el mismo repo: Gemini Neon 4/4 (`pass^2 = 1.00`) vs Carbon (2/4) y modelos Flash. Además, estrenamos `agentfit doctor`."
- **Hashtags sugeridos:** `#FernanApps #IA #AgentesIA #Benchmarks #Programacion #Python #Dev`
