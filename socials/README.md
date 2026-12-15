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
