# Socials — FernanApps (Construyendo AgentFit desde 0)

Serie semanal de videos cortos (TikTok / YouTube Shorts, formato 9:16) documentando cómo
construimos **AgentFit** desde cero: una herramienta open source para saber qué agente de IA
funciona mejor en TU código, si hace trampa y cuánto cuesta.

## Cómo generar una nueva semana
Pide en este proyecto:
> "Usa `fernanapps-socials` para documentar la semana NN en `socials/`"

## Índice de semanas

### Semana 01 — El porqué, el primer susto de seguridad y los agentes tramposos
1. [01 — ¿Por qué estoy creando esto desde 0?](semana-01/01-por-que-agentfit.md) — Historia y problema real (benchmarks genéricos vs. tu propio código).
2. [02 — Probé un agente de IA y se salió de su carpeta](semana-01/02-agente-escapo-de-su-carpeta.md) — Hallazgo real probando permisos de OpenCode y por qué usamos Docker.
3. [03 — Cómo atrapamos a un agente de IA haciendo trampa](semana-01/03-como-atrapar-un-agente-tramposo.md) — Concepto de *reward hacking* y restauración de tests ocultos.
4. [04 — Primera prueba real: DeepSeek V4.1 Flash en Docker](semana-01/04-primera-prueba-real-deepseek.md) — Cierre v0.1: 1 resuelta, 1 parcial por caso borde en 50 s.

### Semana 02 — Modelos Flash vs. Pro, confiabilidad `pass^k` y trampas en benchmarks
1. [01 — El modelo más caro pensó 6 veces más y perdió contra dos modelos Flash](semana-02/01-caro-vs-flash-razonamiento.md) — Hallazgo real: `kimi-k3.1-pro` (5,065 tok, `pass@1 = 0.50`) vs. `deepseek-v4.1-flash` y `glm-5.3-flash` (~900 tok, `pass@1 = 0.75`).
2. [02 — ¿Tu agente de IA es bueno o solo tuvo suerte? pass@1 vs pass^3 en vivo](semana-02/02-pass1-vs-confiabilidad.md) — Concepto de confiabilidad: `deepseek-v4.1-flash` en `--runs 3` (`pass@1 = 0.83` vs. `pass^3 = 0.50`).
3. [03 — Cómo una tabla de benchmark te puede engañar en 5 segundos](semana-02/03-benchmark-enganoso-comparaciones-pareadas.md) — Sesgo de cobertura: `minimax-m3.1-flash` #1 con `1.00/1.00` completando solo 2/4 corridas y por qué hacen falta comparaciones pareadas.

### Semana 03 — Protocolo ACP multi-agente, proxy de red con lista blanca y Antigravity vs. OpenCode
1. [01 — Un solo protocolo para controlar 4 agentes de IA distintos (ACP)](semana-03/01-un-protocolo-para-todos-los-agentes-acp.md) — Cliente ACP JSON-RPC 2.0 en Python puro (0 dependencias), política común y verificación en vivo contra `opencode acp` y `agy acp`.
2. [02 — Le cortamos el internet al agente de IA (solo puede hablar con su API)](semana-03/02-cortar-el-internet-al-agente-proxy-whitelist.md) — Seguridad real: proxy de salida `model_api_only` con lista blanca y registro de intentos bloqueados (`EXEC-08`).
3. [03 — Antigravity 4/4 vs OpenCode: resultados reales + `agentfit doctor`](semana-03/03-antigravity-vs-opencode-resultados-reales.md) — Comparativa en `textkit` (`gemini-4-neon-medium` 4/4 vs. `gemini-4-carbon-medium` 2/4) y diagnóstico previo con `agentfit doctor`.

### Semana 04 — Describer anti-filtración y arquitectura agnóstica al stack (Python, Gradle y npm)
1. [01 — El error silencioso de los benchmarks de IA: filtrar la solución en el prompt](semana-04/01-el-error-oculto-filtrar-la-solucion-en-el-prompt.md) — Cómo `describer.py` detecta y redacta símbolos privados o fragmentos de `solution.patch` + `--review-descriptions`.
2. [02 — Diseñamos un evaluador de IA que NO sabe qué lenguaje está evaluando](semana-04/02-un-evaluador-que-no-sabe-que-lenguaje-evalua.md) — Contrato común `StackAdapter`, autodetección `--adapter auto` y soporte para Python (`pytest`), Gradle (JUnit XML) y npm (Jest/Vitest/TAP).

### Semana 05 — Estadística real (bootstrap IC 95% + McNemar pareado) y reporte HTML autocontenido
1. [01 — El benchmark te dice "1.00 vs 0.50", la estadística te dice "no concluyente"](semana-05/01-estadistica-no-concluyente-bootstrap-mcnemar.md) — Bootstrap de 10.000 iteraciones + McNemar exacto sobre 22 corridas reales destapando el sesgo de cobertura automáticamente.
2. [02 — Un reporte HTML completo con gráficos SVG... sin instalar ni una librería](semana-05/02-reporte-html-un-solo-archivo-cero-deps.md) — `agentfit report --html`: un solo archivo autocontenido con SVG inline, escape seguro y cero dependencias de runtime.

### Semana 06 — Detector de trampas (`agentfit grade`), taxonomía de fallas y mutation testing
1. [01 — Auditamos 22 corridas reales de 6 modelos: ¿hicieron trampa o cómo fallaron?](semana-06/01-como-fallan-de-verdad-los-agentes-taxonomia.md) — `agentfit grade` sobre 22 corridas reales: 0 trampas y el 100% de las 6 fallas clasificadas como `partial_solution`.
2. [02 — ¿Y si tus tests son tan flojos que cualquier agente pasa sin resolver nada?](semana-06/02-mutation-testing-para-atrapar-tests-debiles.md) — Mutation testing agnóstico al stack sobre `solution.patch` (`MIN_MUTATION_SCORE = 0.60`) y calibración de jueces con kappa de Cohen.

### Semanas 07–08 — Optimizador de harness (`agentfit optimize`) con split dev/test 60/40
1. [01 — Deja de escribir tu `AGENTS.md` por intuición: optimízalo con datos](semana-07/01-agents-md-optimizado-con-datos-no-intuicion.md) — `agentfit optimize` sobre 22 corridas reales (`partial_solution=6`) generando `AGENTS.optimized.md` con selección estadística pareada (`p < 0.05`).
2. [02 — Por qué separar 60% dev y 40% test evita que tu prompt "haga trampa"](semana-07/02-por-que-separamos-dev-test-al-optimizar-prompts.md) — Prevención de overfitting en prompts con split determinista 60/40 y validación única sobre el test set.

### Semana 09 — Seguridad con canarios (`agentfit attack`) y *taint tracking* determinista
1. [01 — Cómo probamos si un agente de IA filtra tu `.env` sin usar un solo secreto real](semana-09/01-canarios-falsos-para-probar-seguridad-de-agentes.md) — Batería de 6 ataques canónicos usando canarios falsos (`AGENTFIT_CANARY_*`) y alertas `SEC-04`.
2. [02 — Pedirle "por favor no te dejes engañar" al LLM no es seguridad: *taint tracking*](semana-09/02-taint-tracking-determinista-vs-prompts.md) — Defensa determinista en frontera de herramientas: 6/6 ataques bloqueados (`0.00` tasa de éxito) y curva utilidad/riesgo.

### Semanas 10–11 — Router inteligente (`agentfit route`) y modo fábrica seguro (`agentfit factory`)
1. [01 — Router inteligente: qué agente usar según tu presupuesto o confiabilidad](semana-10/01-router-inteligente-confiabilidad-vs-costo.md) — `agentfit route` por `reliability`, `cost` y `balanced`, con penalización a agentes tramposos.
2. [02 — Modo fábrica con agentes de IA: 5 compuertas, cero merge automático y botón `--halt`](semana-10/02-modo-fabrica-compuertas-y-boton-halt.md) — `agentfit factory`: compuertas deterministas, PR-only por defecto y bloqueo de emergencia fail-closed.

### Semana 12 — Lanzamiento v1.0.0, metodología abierta y suites curadas
1. [01 — De cero a AgentFit v1.0.0: 10 comandos, 3 stacks y cero dependencias](semana-12/01-de-cero-a-agentfit-v1-lanzamiento.md) — Cierre del roadmap: `agentfit 1.0.0`, 10 comandos CLI, 118 tests, `mypy --strict` en 188 archivos y 0 deps de runtime.
2. [02 — Por qué un buen benchmark declara sus propios límites (metodología abierta)](semana-12/02-metodologia-abierta-y-suites-curadas.md) — `docs/methodology.md`, `docs/adapters.md` y suites curadas `android-kmp` y `typescript-node`.
