# 01 — Un solo protocolo para controlar 4 agentes de IA distintos (ACP)

- **Semana:** Semana 03
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Explicar qué es ACP (Agent Client Protocol) y cómo evitamos casarnos con un solo proveedor
- **Evidencia real del repo:** commit `ec4d94a` (`src/agentfit/features/execution/data/acp_client.py`, `acp_protocol.py`, `acp_registry.py`), handshake verificado en vivo contra `opencode acp` (v2.5.1) y `agy acp` (v1.5.31), y 9 tests pasando con agente falso (`test_acp_policy.py`, `test_acp_client_integration.py`)

## Gancho (0–3 s)
> "Cada agente de IA tiene su propio CLI y sus propias mañas... hasta que usas un mismo protocolo para todos."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Cada agente de código habla un idioma distinto: OpenCode, Antigravity, Claude Code, Codex. | 4 agentes, 4 CLIs distintos | Logos/etiquetas de los 4 agentes con cables enredados |
| 3–13 s | Si programas una integración a mano para cada uno, tu evaluador se vuelve imposible de mantener y comparar de forma justa. | El problema: 1 integración por agente | Diagrama caótico de 4 parsers distintos rompiéndose |
| 13–28 s | Por eso esta semana implementamos un cliente ACP en Python puro, usando JSON-RPC 2.0 sobre stdio y cero dependencias externas. | ACP = 1 protocolo para todos (0 deps) | Diagrama limpio: `AgentFit` → `ACP (JSON-RPC 2.0)` → los 4 agentes |
| 28–42 s | Lo mejor: todos pasan por la misma política de permisos y cada sesión se graba en JSONL con secretos redactados automáticamente. | Mismas reglas + grabación JSONL | Vista de terminal mostrando handshake `initialize` + `session/new` |
| 42–52 s | Ya probamos el handshake en vivo con OpenCode y Antigravity, y tenemos un agente falso para testear todo sin gastar un centavo. | Verificado en vivo + 9 tests | Check verde: `opencode acp v2.5.1` y `agy acp v1.5.31` |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Cuántos agentes de código tienes instalados hoy y cuál usas de verdad todos los días?"
- **Caption corto:** "Conectamos OpenCode, Antigravity, Claude Code y Codex bajo un mismo protocolo ACP en Python puro (0 dependencias). Así construimos AgentFit desde cero."
- **Hashtags sugeridos:** `#FernanApps #IA #Programacion #AgentesIA #ACP #OpenSource #Dev`
