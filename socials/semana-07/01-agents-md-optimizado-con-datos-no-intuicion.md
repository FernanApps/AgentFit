# 01 — Deja de escribir tu `AGENTS.md` por intuición: optimízalo con datos

- **Semana:** Semana 07–08
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Mostrar cómo `agentfit optimize` convierte las fallas reales en un `AGENTS.optimized.md` medible
- **Evidencia real del repo:** `src/agentfit/features/harness/` (`variants.py`, `optimizer.py`, `optimize_command.py`) y corrida real `uv run agentfit optimize agentfit_out/practice/runs-go-compare --out agentfit_out/practice/harness` (`partial_solution=6` → `fix_partial_solution` → `AGENTS.optimized.md`)

## Gancho (0–3 s)
> "La mayoría escribe su `AGENTS.md` copiando consejos de X... sin medir si realmente mejora al agente."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Casi todos escribimos `AGENTS.md` o `CLAUDE.md` a ojo: "sé conciso", "piensa paso a paso"... pero ¿eso sube tu tasa de éxito? | `AGENTS.md` a ojo vs con datos | Archivo `AGENTS.md` lleno de reglas genéricas tachándose |
| 3–16 s | Esta semana construimos `agentfit optimize`: lee tus corridas reales, detecta qué falla domina en tu repositorio y genera variantes enfocadas en atacar exactamente ese problema. | Taxonomía → variantes reales | Flujo: `run.json` → `partial_solution=6` → `fix_partial_solution` |
| 16–30 s | Lo corrimos sobre nuestras 22 corridas reales. Como las 6 fallas fueron soluciones parciales, el optimizador generó `AGENTS.optimized.md` con una regla concreta de verificación de casos borde antes de cerrar. | `AGENTS.optimized.md` listo | Terminal real mostrando `agentfit optimize` y el archivo generado |
| 30–42 s | Y el motor solo acepta una variante si mejora `pass^k` con significancia estadística pareada (`p < 0.05`). Si no mejora de verdad, se queda con la base. | Solo acepta si `p < 0.05` | Check verde: `improved_dev_paired` vs rechazado `not_statistically_significant` |
| 42–52 s | Reglas probadas con evidencia, no superstición de prompts. 109 tests pasando en AgentFit. | 109 tests · `agentfit optimize` | Logo de FernanApps + adelanto de Semana 9 (seguridad y ataques con canarios) |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Tienes un `AGENTS.md` o `CLAUDE.md` en tu repo y alguna vez mediste si realmente ayuda o solo gasta tokens?"
- **Caption corto:** "Estrenamos `agentfit optimize`: analiza tus fallas reales, genera variantes de `AGENTS.md` y solo conserva las que mejoran `pass^k` con significancia pareada."
- **Hashtags sugeridos:** `#FernanApps #IA #AgentesIA #PromptEngineering #AGENTSmd #Python #Dev`
