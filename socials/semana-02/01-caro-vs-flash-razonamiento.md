# 01 — El modelo más caro pensó 6 veces más y perdió contra dos modelos Flash

- **Semana:** Semana 02
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Mostrar hallazgo real: más tokens de razonamiento y más tiempo no garantizan mejores resultados en código real.
- **Evidencia real del repo:** comparativa de modelos en OpenCode Go con `agentfit run --runs 2` y `agentfit report` sobre `textkit` (commit `5e91592` y `SESSION.md`).

## Gancho (0–3 s)
> "El modelo más caro pensó 6 veces más… y aun así perdió contra dos modelos Flash."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | El modelo más caro pensó 6 veces más… y aun así perdió contra dos modelos Flash. | **6x más pensamiento · Menor puntaje** | Gráfico de barras animado comparando tokens de razonamiento vs. `pass@1`. |
| 3–13 s | Pusimos a competir tres modelos dentro de Docker usando **AgentFit**: 4 corridas cada uno resolviendo bugs reales de `textkit`. | **4 corridas en Docker · Mismos bugs reales** | Tarjeta de experimento con el pipeline `agentfit run --runs 2` → `agentfit report`. |
| 13–26 s | **Kimi K3.1 Pro** gastó **5,065 tokens** de razonamiento y tardó entre **41 y 68 segundos** por corrida. ¿Su resultado? **`pass@1` de 0.50**. | **`kimi-k3.1-pro` · 5,065 tok · 41–68 s · `pass@1 = 0.50`** | Barra larga de tokens y reloj corriendo lento; marcador final en `0.50`. |
| 26–40 s | Mientras tanto, **DeepSeek V4.1 Flash** usó solo **872 tokens** en **14 a 27 segundos** y **GLM-5.3 Flash** usó **900 tokens** en **20 a 39 segundos**. Ambos sacaron **`pass@1` de 0.75**. | **DeepSeek Flash: 872 tok · 14–27 s · `0.75` / GLM Flash: 900 tok · 20–39 s · `0.75`** | Dos barras cortas y rápidas superando a la barra gigante de Kimi. |
| 40–50 s | Pensar más largo no siempre es pensar mejor: a veces solo es pagar más y esperar más. Por eso medimos en tu propio repo. Sigue a **FernanApps**. | **Más tokens ≠ Mejor código · FernanApps** | Cierre con tabla resumen y logo de FernanApps. |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Prefieres un modelo rápido tipo Flash o uno que razone más largo para tu código?"
- **Caption corto:** "Pusimos a competir modelos en Docker con AgentFit: Kimi K3.1 Pro usó 5,065 tokens de razonamiento y sacó 0.50; DeepSeek V4.1 Flash y GLM-5.3 Flash usaron ~900 tokens y sacaron 0.75. #FernanApps"
- **Hashtags sugeridos:** `#FernanApps #IA #DeepSeek #GLM #Kimi #AgentesIA #Programacion #Dev`
