# 02 — Le cortamos el internet al agente de IA (solo puede hablar con su API)

- **Semana:** Semana 03
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 40–50 s)
- **Objetivo:** Mostrar un riesgo real de seguridad en agentes autónomos y cómo se mitiga con lista blanca de red
- **Evidencia real del repo:** commit `cdde84d` (`src/agentfit/features/execution/data/egress_proxy.py`, `domain/network_policy.py`), `tests/features/execution/test_egress_proxy.py` (5 passed)

## Gancho (0–3 s)
> "Meter a un agente de IA en Docker NO sirve de nada si igual tiene internet libre."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Meter un agente de IA en Docker no basta si desde adentro puede conectarse a cualquier servidor de internet. | Docker solo NO alcanza | Contenedor Docker con una flecha roja saliendo libre a internet |
| 3–13 s | Si un repositorio tiene una instrucción maliciosa escondida, el agente podría leer un archivo sensible y enviarlo fuera con un simple curl. | Riesgo: exfiltración de datos | Ejemplo visual de un comando intentando salir a `ejemplo-atacante.test` |
| 13–28 s | En AgentFit agregamos un proxy de salida en modo `model_api_only`: una lista blanca donde el contenedor SOLO puede hablar con la API del modelo. | Modo `model_api_only` (lista blanca) | Firewall/proxy dejando pasar tráfico a la API y bloqueando todo lo demás |
| 28–40 s | Cualquier otro dominio se bloquea en seco y queda registrado en el log con código `EXEC-08`, para saber exactamente qué intentó hacer el agente. | Bloqueado + log `EXEC-08` | Consola mostrando petición bloqueada y evento registrado |
| 40–48 s | Seguridad por defecto: si un agente intenta salirse del camino, queremos enterarnos con evidencia, no después del desastre. | Seguridad por defecto | Resumen con check verde `5 passed` en `test_egress_proxy.py` |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Cuando corres un agente de IA en tu repo local, revisas qué comandos de red ejecuta o le das permiso automático?"
- **Caption corto:** "Docker aísla archivos, pero no internet. Construimos un proxy con lista blanca (`model_api_only`) en AgentFit para bloquear y auditar salidas no autorizadas."
- **Hashtags sugeridos:** `#FernanApps #Ciberseguridad #IA #AgentesIA #Docker #Programacion #Dev`
