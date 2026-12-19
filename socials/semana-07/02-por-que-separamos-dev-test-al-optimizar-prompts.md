# 02 — Por qué separar 60% dev y 40% test evita que tu prompt "haga trampa"

- **Semana:** Semana 07–08
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 40–50 s)
- **Objetivo:** Explicar el sobreajuste (*overfitting*) en optimización de prompts/harness y cómo el split 60/40 lo evita
- **Evidencia real del repo:** `src/agentfit/features/harness/domain/split.py` (`DEFAULT_DEV_RATIO = 0.60`), `domain/optimizer.py` (validación única sobre `test_tasks`), `tests/features/harness/test_optimizer.py`

## Gancho (0–3 s)
> "Si ajustas tus prompts mirando los mismos casos con los que evalúas, te estás engañando solo."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | En machine learning es regla número uno, pero en agentes de IA casi nadie la aplica: nunca evalúes en los mismos casos con los que afinaste tu prompt. | Overfitting de prompts | Misma lista de tareas marcada como "ajustar" y "calificar" en rojo |
| 3–15 s | Si retocas tu `AGENTS.md` hasta que pase tus 10 tareas de prueba, puede que solo hayas memorizado esas 10 tareas y en el mundo real empeore. | Memorizar ≠ mejorar | Gráfica: sube en dev (1.00) pero se desploma en tareas nuevas |
| 15–29 s | Por eso en `agentfit optimize` partimos las tareas de forma determinista: 60% **dev set** para probar variantes y 40% **test set** guardado bajo llave. | Split 60% dev / 40% test | Diagrama limpio con candado en el 40% `test_tasks` |
| 29–40 s | El bucle optimizador SOLO toca el dev set. Cuando elige una variante ganadora con significancia pareada, abre el test set **una sola vez** para comprobar si generaliza de verdad. | Test set se abre UNA sola vez | Test real `assert evaluator.test_calls == ["baseline", "strong"]` |
| 40–48 s | Ingeniería de verdad para agentes de IA. Próxima semana: ataques de seguridad con canarios y *taint tracking*. | Próximo: Seguridad (Semana 9) | Logo de FernanApps |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Cuando ajustas un prompt o sistema de IA, guardas casos de prueba aparte que nunca miras durante el ajuste?"
- **Caption corto:** "Cómo evitar el overfitting al optimizar `AGENTS.md`: split determinista 60/40 dev/test y validación única en el test set dentro de AgentFit."
- **Hashtags sugeridos:** `#FernanApps #MachineLearning #IA #AgentesIA #EvaluacionIA #Dev`
