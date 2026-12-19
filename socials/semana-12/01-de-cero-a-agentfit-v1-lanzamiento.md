# 01 — De cero a AgentFit v1.0.0: 10 comandos, 3 stacks y cero dependencias

- **Semana:** Semana 12 (Lanzamiento v1.0.0)
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Cerrar la serie de 12 semanas mostrando el mapa completo de AgentFit v1.0.0
- **Evidencia real del repo:** `pyproject.toml` (`version = "1.0.0"`), `README.md`, `CHANGELOG.md`, `suites/` (`android-kmp`, `typescript-node`), `uv build` (`agentfit-1.0.0-py3-none-any.whl`) y 118 tests pasando con `mypy --strict` en 188 archivos

## Gancho (0–3 s)
> "Empezamos con una carpeta vacía y hoy cerramos AgentFit v1.0.0: 10 comandos, 3 lenguajes y CERO dependencias externas."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Hace 12 semanas del roadmap empezamos a construir desde cero un evaluador open source de agentes de código. Hoy cerramos la v1.0.0. | AgentFit v1.0.0 listo | Terminal ejecutando `uv run agentfit --version` → `agentfit 1.0.0` |
| 3–16 s | El flujo completo ya corre de punta a punta: minar tareas con anti-filtración, validarlas sin flakiness, ejecutar agentes por ACP en Docker con proxy de red y auditar trampas. | `mine → validate → run → grade` | Flujo animado de los primeros comandos |
| 16–30 s | Encima de eso: reporte HTML con bootstrap al 95% y McNemar pareado, optimizador de `AGENTS.md` con split 60/40, ataques con canarios y *taint tracking*, router y modo fábrica con `--halt`. | `report · optimize · attack · route · factory` | Lista rápida de comandos + suites curadas `android-kmp` y `typescript-node` |
| 30–43 s | Todo en Python puro con cero dependencias de runtime, 118 tests pasando, mypy estricto en 188 archivos y licencia Apache-2.0 con NOTICE. | 0 deps · 118 tests · mypy strict | Consola con `118 passed` y `dist/agentfit-1.0.0-py3-none-any.whl` |
| 43–52 s | Ahora viene lo más divertido: lanzar pruebas reales con agentes vivos sobre repos reales y publicar los resultados con evidencia en FernanApps. | Siguiente: pruebas en vivo | Logo de FernanApps + invitación a seguir el canal |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Sobre qué repositorio open source te gustaría ver la primera comparativa completa de agentes con AgentFit v1.0.0?"
- **Caption corto:** "Cerramos el roadmap de 12 semanas: AgentFit v1.0.0 listo con 10 comandos CLI, 3 adaptadores, 118 tests, mypy estricto y cero dependencias de runtime."
- **Hashtags sugeridos:** `#FernanApps #AgentFit #OpenSource #IA #AgentesIA #Python #Dev`
