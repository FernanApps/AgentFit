# 01 — Auditamos 22 corridas reales de 6 modelos: ¿hicieron trampa o cómo fallaron?

- **Semana:** Semana 06
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Mostrar la taxonomía de fallas y el detector de trampas (`agentfit grade`) corriendo sobre datos reales
- **Evidencia real del repo:** `src/agentfit/features/detectors/` (`hacking_rules.py`, `taxonomy.py`, `grade_command.py`) y corrida real `uv run agentfit grade agentfit_out/practice/runs-go-compare` (22 corridas, 6 modelos: 0 trampas, 16 resueltas, 6 fallas — todas `partial_solution`)

## Gancho (0–3 s)
> "Decir que un agente de IA 'falló' no sirve de nada. Hay 6 formas muy distintas de fallar."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Si tu evaluador solo dice "pasó" o "falló", no sabes qué arreglar en tus prompts ni en tu `AGENTS.md`. | "Falló" no explica nada | Etiqueta roja genérica `FAILED` partiéndose en 6 categorías |
| 3–15 s | Esta semana construimos `agentfit grade`: audita cada `agent.patch` buscando trampas — como `@pytest.mark.skip`, `@Ignore`, `.skip(` o detectar `PYTEST_CURRENT_TEST` — y clasifica cada falla en 6 tipos. | Trampas + 6 tipos de falla | Lista rápida: Trampa, Se rindió, Bucle, Rompió build, Parcial, Malinterpretó |
| 15–30 s | Lo corrimos en vivo sobre nuestras 22 corridas reales con 6 modelos distintos. El hallazgo: 0 trampas, 0 bucles, 0 builds rotos... pero el 100% de las 6 fallas fueron soluciones parciales. | 22 corridas reales · 6/6 fallas = Parcial | Tabla real de `uv run agentfit grade` en terminal |
| 30–42 s | ¿Por qué importa esto? Porque ahora sabemos exactamente qué atacar la próxima semana: no necesitamos limitar bucles, necesitamos reglas en `AGENTS.md` que obliguen a revisar casos borde. | Datos → mejor `AGENTS.md` | Flecha de `Parcial (6)` hacia `Optimizador de harness (Semana 7)` |
| 42–52 s | Medir cómo falla un agente vale diez veces más que un porcentaje suelto. 104 tests pasando y todo open source en FernanApps. | 104 tests · `agentfit grade` | Check verde + logo de FernanApps |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Cuál es la falla que más te saca de quicio cuando programas con un agente de IA: que entre en bucle, que rompa el build o que se olvide casos borde?"
- **Caption corto:** "Estrenamos `agentfit grade` sobre 22 corridas reales de 6 modelos: 0 trampas y el 100% de las fallas fueron soluciones parciales. Así diseñamos un evaluador útil."
- **Hashtags sugeridos:** `#FernanApps #IA #AgentesIA #RewardHacking #Programacion #Python #Dev`
