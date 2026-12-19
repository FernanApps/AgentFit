# 01 — El error silencioso de los benchmarks de IA: filtrar la solución en el prompt

- **Semana:** Semana 04
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 40–50 s)
- **Objetivo:** Explicar qué es la filtración de solución (*solution leakage*) al evaluar agentes y cómo la detectamos en código
- **Evidencia real del repo:** `src/agentfit/features/mining/domain/describer.py`, `src/agentfit/features/mining/cli/command.py` (`--review-descriptions`), `tests/features/mining/test_describer.py` (8 passed)

## Gancho (0–3 s)
> "Muchos benchmarks de IA parecen dar resultados increíbles... porque sin querer le soplaron la respuesta al agente."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Cuando minas tareas desde tu historial de git, el mensaje del commit puede arruinar todo el experimento. | El error oculto: *solution leakage* | Mensaje de commit resaltado en rojo revelando una función privada |
| 3–14 s | Por ejemplo: si el commit dice "agregar helper `_guard_zero_divisor`" o copia una línea exacta del parche, ya no estás midiendo si el agente razona, sino si sabe copiar. | Le estás soplando la solución | Comparación entre `commit_message` y `solution.patch` con coincidencia marcada |
| 14–28 s | Esta semana construimos `describer.py` en AgentFit: analiza `solution.patch`, detecta símbolos privados nuevos o fragmentos del diff y los redacta automáticamente. | Detector anti-filtración | Flujo visual: `issue` → `commit` → detector de fugas → `[redacted]` o resumen desde tests |
| 28–40 s | Si el mensaje queda vacío tras limpiar, genera una descripción basada solo en los nombres de los tests, nunca en la solución. Y con `--review-descriptions` puedes auditar cada tarea. | `--review-descriptions` | Tabla de terminal mostrando `Fuente`, `Redactada: sí/no` y descripción limpia |
| 40–48 s | Evaluar agentes sin rigor solo genera humo. En AgentFit cada tarea pasa por control anti-filtración antes de correr un solo modelo. | Cero respuestas sopladas (8 tests) | Check verde `test_describer.py — 8 passed` |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Alguna vez probaste un agente de IA y te diste cuenta después de que el prompt ya le daba media respuesta?"
- **Caption corto:** "Si el mensaje del commit nombra la función privada de la solución, el benchmark está sesgado. Así construimos el describer anti-filtración en AgentFit."
- **Hashtags sugeridos:** `#FernanApps #IA #AgentesIA #Benchmarks #IngenieriaDeSoftware #Python #Dev`
