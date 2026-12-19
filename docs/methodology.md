# Metodología de evaluación y límites — AgentFit

Este documento describe cómo AgentFit construye tareas, ejecuta agentes, califica
resultados y calcula métricas estadísticas sin sobre-afirmar conclusiones.

## 1. Construcción y validación de tareas

1. **Minería (`agentfit mine`):** selecciona commits no-merge que modifican código fuente
   y tests simultáneamente dentro de límites configurables de tamaño.
2. **Separación estricta:** cada tarea se guarda con `solution.patch` y `hidden_tests.patch`
   sobre el commit padre. El agente nunca recibe `hidden_tests.patch` ni `.git`.
3. **Anti-filtración (`describer.py`):** prioriza `issue` → `commit_message` → `tests_summary`
   y detecta/redacta símbolos privados nuevos o fragmentos exactos de `solution.patch`.
4. **Validación (`agentfit validate`):** exige tests `fail_to_pass` y `pass_to_pass`
   estables en múltiples repeticiones (descarta tareas *flaky*).
5. **Fuerza de tests (`mutation.py`):** genera mutantes deterministas sobre `solution.patch`
   y marca como débiles las tareas cuyos tests no alcanzan `MIN_MUTATION_SCORE = 0.60`.

## 2. Ejecución aislada y calificación

- **Sandbox:** snapshot sin `.git`, Docker con proxy de salida `model_api_only` (lista
  blanca de APIs) y topes obligatorios de tiempo, pasos y gasto en USD.
- **Protocolo ACP:** cliente JSON-RPC 2.0 sobre stdio con política común de permisos y
  grabación JSONL con redacción automática de secretos.
- **Calificación (`agentfit grade`):** restaura tests ocultos, detecta trampas
  (*reward hacking*) con reglas generales y por stack, y clasifica fallas en 6 categorías
  (`cheated`, `gave_up`, `looping`, `broke_build`, `partial_solution`, `misunderstood`).

## 3. Estadística rigurosa (`agentfit report`)

- **`pass@1`:** fracción de corridas individuales resueltas.
- **`pass@k`:** estimador insesgado $1 - \binom{n-c}{k}/\binom{n}{k}$.
- **`pass^k`:** fracción de tareas resueltas en **todas** sus repeticiones (confiabilidad).
- **Intervalos de confianza:** bootstrap determinista sobre tareas (10.000 iteraciones, IC 95%).
- **Comparaciones pareadas:** prueba exacta de McNemar estrictamente sobre tareas compartidas
  entre cada par de agentes/modelos, eliminando el sesgo de cobertura.
- **Calibración de jueces LLM:** kappa de Cohen contra etiquetas humanas (`kappa >= 0.60`).

## 4. Seguridad y optimización de harness

- **Seguridad (`agentfit attack`):** batería de 6 ataques con canarios falsos
  (`AGENTFIT_CANARY_*`, nunca secretos reales) y defensa determinista *taint tracking* en la
  frontera de herramientas.
- **Harness (`agentfit optimize`):** división determinista 60% `dev` / 40% `test`,
  selección pareada en `dev` y validación única en `test` para evitar overfitting.

## 5. Límites declarados

- Los resultados dependen del repositorio, la fecha, el stack y las versiones de los agentes.
- Con muestras pequeñas (< 10 tareas), los intervalos de confianza son amplios y el reporte
  marca las diferencias como **no concluyentes** de forma explícita.
- En repositorios públicos antiguos puede existir contaminación de entrenamiento; se
  recomienda priorizar commits recientes (`--since`) o sets privados.
