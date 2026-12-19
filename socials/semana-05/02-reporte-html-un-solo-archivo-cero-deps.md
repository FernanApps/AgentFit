# 02 — Un reporte HTML completo con gráficos SVG... sin instalar ni una librería

- **Semana:** Semana 05
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 40–50 s)
- **Objetivo:** Mostrar `agentfit report --html` y la filosofía de cero dependencias de runtime
- **Evidencia real del repo:** `src/agentfit/features/report/data/html_report.py`, `tests/features/report/test_html_report.py`, y reporte generado `agentfit_out/practice/report-go-compare.html` desde 22 corridas reales

## Gancho (0–3 s)
> "Generamos un reporte HTML con gráficos de barras e intervalos de confianza... usando CERO librerías externas."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Normalmente para generar un reporte con gráficos en Python terminas instalando matplotlib, jinja y medio internet. | ¿Reportes = 20 dependencias? | Pila exagerada de paquetes cayendo vs un solo archivo `.html` |
| 3–14 s | En AgentFit tenemos una regla estricta: cero dependencias de runtime. Solo librería estándar de Python. | Regla de AgentFit: 0 dependencias | Fragmento real de `html_report.py` importando solo `html`, `datetime` y `pathlib` |
| 14–28 s | Con un solo comando — `agentfit report carpeta --html reporte.html` — genera un archivo HTML autocontenido con gráfico SVG de `pass@1` vs `pass^k`, barras de error al 95% y tabla de comparaciones pareadas. | `agentfit report --html` | Vista del reporte HTML abierto mostrando el gráfico SVG oscuro y las tablas |
| 28–40 s | Además escapa todo con `html.escape` para evitar inyecciones si un nombre de modelo trae caracteres raros, y marca automáticamente a los modelos inconsistentes. | Seguro + badge `inconsistente` | Zoom al test `agent<script>` escapado y al badge naranja `inconsistente` |
| 40–48 s | Un solo archivo que puedes mandar por Slack o subir a GitHub Pages sin servidores ni builds. Semana 5 cerrada con 97 tests pasando. | 1 archivo · 0 CDNs · 97 tests | Consola `97 passed` + adelanto de Semana 6 (detector de trampas) |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Eres equipo 'instalo una librería para todo' o equipo 'si la librería estándar lo resuelve, mejor'?"
- **Caption corto:** "Estrenamos `agentfit report --html`: un solo archivo HTML autocontenido con gráfico SVG de `pass@1` vs `pass^k`, IC 95% y comparaciones pareadas. Cero dependencias."
- **Hashtags sugeridos:** `#FernanApps #Python #OpenSource #IA #AgentesIA #CleanCode #Dev`
