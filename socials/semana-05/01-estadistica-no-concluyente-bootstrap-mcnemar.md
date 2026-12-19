# 01 — El benchmark te dice "1.00 vs 0.50", la estadística te dice "no concluyente"

- **Semana:** Semana 05
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Explicar por qué los rankings de IA sin intervalos de confianza ni comparaciones pareadas engañan
- **Evidencia real del repo:** `src/agentfit/features/report/domain/statistics.py` (bootstrap 10.000 iteraciones + McNemar exacto en Python puro) y corrida real `uv run agentfit report agentfit_out/practice/runs-go-compare` (22 corridas, 6 modelos)

## Gancho (0–3 s)
> "Un modelo sacó 1.00 y el otro 0.50... pero nuestro propio código marcó la diferencia como NO CONCLUYENTE."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Ves una tabla donde un modelo saca 1.00 y otro 0.50, y tu cerebro ya eligió ganador. Error clásico. | 1.00 vs 0.50 ≠ ganador seguro | Tabla real con `gemini-4-neon-medium` (1.00) y `deepseek-v4.1-flash` (0.50) |
| 3–15 s | En nuestra comparativa real sobre 2 tareas, `minimax-m3.1-flash` salía con `1.00`, pero solo había completado 1 tarea. Comparar promedios sueltos te engaña. | Promedios sueltos mienten | Fila de `minimax-m3.1-flash` resaltando `2 corridas` vs `4 corridas` |
| 15–30 s | Esta semana metimos estadística de verdad en AgentFit: bootstrap de 10.000 iteraciones para intervalos de confianza al 95% y prueba exacta de McNemar solo sobre tareas compartidas. | Bootstrap 10k + McNemar exacto | Terminal mostrando columnas `IC 95% pass^k`, `Tareas`, `Δ pass^k` y `p-McNemar` |
| 30–42 s | Al correrlo sobre nuestros datos reales, el código destapó solo el sesgo: `minimax` quedó en `1 tarea compartida, Δ +0.00, p = 1.0000: no concluyente`. | `Veredicto: no concluyente` | Zoom a la tabla de comparaciones pareadas con etiqueta `no concluyente` |
| 42–52 s | Sin humo ni rankings falsos: si la muestra es chica, AgentFit te lo dice en la cara antes de que cambies de modelo por intuición. | Estadística real, cero dependencias | Cierre con logo de FernanApps y `97 tests passed` |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Cuántos benchmarks de IA que ves en redes traen intervalos de confianza o tamaño de muestra?"
- **Caption corto:** "Agregamos bootstrap (10.000 iteraciones) y prueba exacta de McNemar a AgentFit. Al correrlo sobre nuestros datos reales, marcó las diferencias en muestra chica como 'no concluyentes'."
- **Hashtags sugeridos:** `#FernanApps #IA #Estadistica #AgentesIA #Benchmarks #Python #Dev`
