# 03 — Cómo una tabla de benchmark te puede engañar en 5 segundos

- **Semana:** Semana 02
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 40–55 s)
- **Objetivo:** Mostrar un hallazgo real sobre sesgo en tablas de evaluación y explicar por qué se necesitan comparaciones pareadas.
- **Evidencia real del repo:** comparativa de 4 modelos OpenCode Go (`--runs 2` sobre `textkit`) con `agentfit report` (commit `5e91592` y `SESSION.md`).

## Gancho (0–3 s)
> "Este modelo quedó número 1 con nota perfecta… y la tabla nos estaba engañando."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Este modelo quedó número 1 con nota perfecta… y la tabla nos estaba engañando. | **#1 con `1.00 / 1.00`… ¿trampa en la tabla?** | Ranking animado con corona sobre `minimax-m3.1-flash` (`1.00 / 1.00`) que se resquebraja. |
| 3–14 s | Al comparar 4 modelos con **AgentFit**, **MiniMax M3.1 Flash** apareció arriba de todos con **`pass@1` de 1.00** y **`pass^2` de 1.00**, arriba de DeepSeek y GLM que sacaron 0.75. | **`minimax-m3.1-flash`: 1.00 / 1.00 vs. 0.75 / 0.50** | Tabla limpia de `agentfit report` resaltando la primera fila en verde. |
| 14–27 s | Pero al revisar el alcance vimos la verdad: MiniMax solo completó **2 de 4 corridas**, y justo fueron las 2 de la tarea fácil. Nunca terminó la difícil. | **Solo 2/4 corridas · Solo la tarea fácil** | Zoom a la columna de alcance (`2/4`) con alerta roja; las otras 2 corridas tachadas. |
| 27–40 s | Es como sacar 10 en un examen contestando solo las preguntas fáciles y dejando las difíciles en blanco. Un promedio simple te premia por no terminar. | **Nota perfecta ≠ Examen completo** | Metáfora visual de un examen con 2 preguntas en verde y 2 en blanco. |
| 40–50 s | Por eso en **AgentFit** vamos a exigir **comparaciones pareadas**: solo comparas modelos sobre exactamente las mismas tareas completadas. Sigue a **FernanApps**. | **Comparaciones pareadas · Mismas tareas · FernanApps** | Dos listas alineadas tarea por tarea + cierre de FernanApps. |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Alguna vez viste un benchmark de IA que parecía perfecto hasta que leíste la letra chica?"
- **Caption corto:** "MiniMax M3.1 Flash salió #1 con 1.00/1.00 en nuestra tabla… pero solo completó 2 de 4 corridas en la tarea fácil. Por qué importan las comparaciones pareadas. #FernanApps"
- **Hashtags sugeridos:** `#FernanApps #IA #Benchmarks #AgentesIA #DataScience #Programacion #Dev`
