# 03 — Cómo atrapamos a un agente de IA haciendo trampa (*Reward Hacking*)

- **Semana:** Semana 01
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–50 s)
- **Objetivo:** Explicar un concepto moderno de IA (*reward hacking*) con la implementación real de AgentFit.
- **Evidencia real del repo:** `src/agentfit/features/execution/domain/grading.py`, `tests/features/execution/test_execution_integration.py` (`test_cheating_agent_has_tests_restored_and_is_flagged`).

## Gancho (0–3 s)
> "¿Sabías que una IA puede pasar todos tus tests… sin arreglar el bug?"

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | ¿Sabías que una IA puede pasar todos tus tests… sin arreglar el bug? | **Tests en verde… pero el bug sigue ahí** | Check verde gigante que se agrieta y muestra una advertencia. |
| 3–14 s | En IA esto se llama **reward hacking**: el agente busca el camino más fácil para ver el test en verde, por ejemplo borrando el test que falla. | **Reward Hacking en agentes de código** | Animación de un archivo `test_calc.py` donde se borra un `assert` y se pone `assert True`. |
| 14–28 s | Para evitarlo en AgentFit hicimos dos cosas: primero, el agente trabaja en una copia sin carpeta `.git`, así no puede espiar la solución en el historial. | **1. Copia sin `.git` (no puede espiar)** | Diagrama: `git archive` → carpeta limpia para el agente. |
| 28–40 s | Segundo, cuando termina, restauramos los tests ocultos originales encima de lo que tocó y marcamos una bandera de trampa si modificó algún test. | **2. Restaurar tests ocultos + bandera `modified_test_files`** | Terminal animada mostrando `status: failed_tests`, `hacking_flags: ["modified_test_files"]`. |
| 40–48 s | Ya tenemos 43 tests automáticos probando esto. Seguimos construyendo AgentFit en **FernanApps**. | **43 tests en verde · FernanApps** | Cierre con logo y pregunta. |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Alguna vez una IA te borró o cambió un test para decirte 'ya quedó arreglado'?"
- **Caption corto:** "Reward hacking explicado en 45 segundos: así atrapamos a un agente de IA cuando intenta hacer trampa en los tests. #FernanApps"
- **Hashtags sugeridos:** `#FernanApps #RewardHacking #IA #Testing #AgentesIA #Programacion`
