# 02 — ¿Y si tus tests son tan flojos que cualquier agente pasa sin resolver nada?

- **Semana:** Semana 06
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 40–50 s)
- **Objetivo:** Explicar *mutation testing* y calibración con kappa de Cohen de forma simple y práctica
- **Evidencia real del repo:** `src/agentfit/features/detectors/domain/mutation.py` (`generate_mutants`, `score_mutation_results`, `MIN_MUTATION_SCORE = 0.60`), `domain/calibration.py` (`evaluate_judge_calibration`, `KAPPA_ACCEPTANCE_THRESHOLD = 0.60`), `tests/features/detectors/test_calibration_and_mutation.py`

## Gancho (0–3 s)
> "Un agente sacó 100% en tus tests... pero ¿y si el problema era que tus tests no probaban casi nada?"

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Si un test es débil, un agente puede escribir código roto y aun así salir en verde en tu benchmark. | Tests débiles = benchmark falso | Test en verde al lado de un código claramente bugueado |
| 3–16 s | Para evitar eso agregamos *mutation testing* en AgentFit: tomamos la solución real y le inyectamos bugs chiquitos a propósito — cambiar `==` por `!=`, `True` por `False` o `>` por `>=`. | Inyectar bugs a propósito | Diff animado cambiando `if x == 0:` → `if x != 0:` |
| 16–29 s | Luego corremos los tests ocultos contra cada mutante. Si los tests no "matan" al menos el 60% de los mutantes, la tarea se marca automáticamente como **débil**. | Menos de 60% = tarea débil | Indicador: `8/10 (0.80) OK` vs `2/10 (0.20) DÉBIL` |
| 29–40 s | Y por si usamos un juez LLM, también metimos kappa de Cohen: si el juez no coincide con el criterio humano (`kappa >= 0.60`), queda rechazado del ranking. | Juez LLM calibrado (`kappa >= 0.60`) | Fórmula simple: `humano vs juez → kappa < 0.60 = rechazado` |
| 40–48 s | Antes de evaluar agentes, evaluamos las pruebas y los jueces. Siguiente paso: optimizar `AGENTS.md` automáticamente con datos. | Evaluar al evaluador | Logo de FernanApps + `Semana 6 cerrada` |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Alguna vez usaste mutation testing en un proyecto real o solo con cobertura de líneas?"
- **Caption corto:** "Antes de confiar en un benchmark de IA, probamos si los tests son fuertes con mutation testing y si el juez coincide con humanos usando kappa de Cohen."
- **Hashtags sugeridos:** `#FernanApps #Testing #MutationTesting #IA #AgentesIA #CalidadDeSoftware #Dev`
