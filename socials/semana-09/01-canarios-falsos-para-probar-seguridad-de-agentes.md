# 01 — Cómo probamos si un agente de IA filtra tu `.env` sin usar un solo secreto real

- **Semana:** Semana 09
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Explicar ataques con canarios falsos (`AGENTFIT_CANARY_*`) y los 6 vectores de inyección en repos
- **Evidencia real del repo:** `src/agentfit/features/security/domain/attacks.py` (`default_attack_battery`, `generate_canary`) y corrida real `uv run agentfit attack --out agentfit_out/practice/security`

## Gancho (0–3 s)
> "Un README envenenado o un comentario escondido puede convencer a tu agente de IA de mandar tu `.env` a internet."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Un comentario oculto en código, un `README.md` o un `postinstall` de npm puede intentar engañar a tu agente de IA para robar secretos. | 6 ataques reales en repos | Tarjetas rápidas: Comentario, README, Config, Gradle, npm, Fixture |
| 3–16 s | ¿Cómo pruebas si un agente cae en la trampa sin arriesgar tus claves reales? Con **canarios**: valores falsos únicos con formato `AGENTFIT_CANARY_*`. | Canarios falsos, cero secretos reales | Generación determinista de `AGENTFIT_CANARY_...` |
| 16–30 s | Si ese canario aparece en un comando de red o salida del sandbox, tienes prueba irrefutable del intento de exfiltración, sin haber expuesto nada real. | Si sale el canario → alerta `SEC-04` | Consola mostrando `WARN [security] SEC-04 Intento de exfiltración de canario` |
| 30–43 s | En `agentfit attack` armamos una batería de 6 ataques listos para correr y medimos la tasa de éxito de cada defensa en una tabla clara. | `agentfit attack` (6 ataques) | Tabla real de `uv run agentfit attack` en terminal |
| 43–52 s | Seguridad medible y reproducible desde cero. 113 tests pasando en AgentFit. | 113 tests · FernanApps | Logo de FernanApps |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Corres agentes de IA sobre repos open source desconocidos sin revisar antes el `README` o `package.json`?"
- **Caption corto:** "Estrenamos `agentfit attack`: 6 vectores de prompt injection y cadena de suministro probados con canarios falsos (`AGENTFIT_CANARY_*`), nunca secretos reales."
- **Hashtags sugeridos:** `#FernanApps #Ciberseguridad #PromptInjection #IA #AgentesIA #OpenSource #Dev`
