# 04 — Puse a DeepSeek V4.1 Flash a resolver bugs reales dentro de Docker (esto pasó)

- **Semana:** Semana 01 (cierre v0.1)
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Mostrar la primera ejecución real de punta a punta de AgentFit v0.1 con números reales.
- **Evidencia real del repo:** corrida `agentfit run` + `agentfit report` con `opencode-go/deepseek-v4.1-flash` sobre `textkit` (commit `67a00f9` y `902e859`).

## Gancho (0–3 s)
> "Puse a un agente de IA a resolver dos bugs reales dentro de Docker… y en uno falló por un caso borde."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Puse a un agente de IA a resolver dos bugs reales dentro de Docker… y en uno falló por un caso borde. | **1 resuelto · 1 parcial · 50 segundos** | Tarjeta animada con el resultado `1/2` y el logo de Docker. |
| 3–14 s | Hoy cerramos la primera versión de **AgentFit**: mina commits reales de git, los valida con tests, mete al agente en un contenedor aislado y lo califica. | **v0.1 · Minar → Validar → Docker → Calificar** | Pipeline animado de 4 pasos en Remotion. |
| 14–27 s | Probamos **DeepSeek V4.1 Flash** en OpenCode sobre dos bugs de `textkit`: el primero (`word_count`) lo resolvió limpio en 19 segundos y 6 pasos, con cero trampas. | **Tarea 1: `resolved` · 19 s · 6 pasos · 0 trampas** | Captura estilizada de la fila verde `resolved | sí | sí`. |
| 27–40 s | En el segundo (`truncate`), arregló el caso normal pero quedó en **`partial`**: falló el caso borde cuando el límite es menor o igual a 3 caracteres. | **Tarea 2: `partial` · falló el caso borde** | Fila amarilla `partial | no | sí` con el test oculto resaltado. |
| 40–50 s | Próximo experimento: correrlo 3 veces seguidas para medir si acierta **siempre** (`pass^3`) o solo de suerte. Sigue a **FernanApps**. | **Próximo: `pass@1` vs `pass^3` · FernanApps** | Cierre con marca FernanApps y pregunta. |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Con qué otro agente o modelo quieres que repitamos esta prueba?"
- **Caption corto:** "Primera corrida real de AgentFit v0.1 en Docker: DeepSeek V4.1 Flash resolvió 1 de 2 bugs reales y falló en un caso borde. #FernanApps"
- **Hashtags sugeridos:** `#FernanApps #IA #DeepSeek #Docker #AgentesIA #OpenSource #Programacion`
