# 02 — Por qué un buen benchmark declara sus propios límites (metodología abierta)

- **Semana:** Semana 12 (Lanzamiento v1.0.0)
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 40–50 s)
- **Objetivo:** Presentar `docs/methodology.md` y las suites curadas `android-kmp` y `typescript-node`
- **Evidencia real del repo:** `docs/methodology.md`, `docs/adapters.md`, `suites/android-kmp/suite.json`, `suites/typescript-node/suite.json` y `tests/suites/test_curated_suites.py`

## Gancho (0–3 s)
> "Desconfía de cualquier benchmark de IA que no te diga dónde falla su propio método."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Un benchmark serio no solo enseña ganadores: publica su metodología, sus fórmulas y exactamente dónde puede fallar. | Metodología abierta | Portada de `docs/methodology.md` |
| 3–16 s | En AgentFit v1.0.0 documentamos todo: por qué usamos `pass^k` además de `pass@1`, por qué marcamos diferencias en muestras chicas como "no concluyentes" y cómo evitar contaminación de datos. | `docs/methodology.md` | Puntos clave: `pass^k`, IC 95%, McNemar, anti-contaminación |
| 16–30 s | También incluimos suites curadas de referencia para Android/KMP (`gradle`) y TypeScript/Node (`npm`), además de la guía `docs/adapters.md` para sumar .NET, Go o Rust. | Suites `android-kmp` + `typescript-node` | Vista de `suites/android-kmp/suite.json` y `typescript-node/suite.json` |
| 30–42 s | Sin cajas negras ni rankings mágicos: cada número es auditable desde los archivos `run.json` y `recording.jsonl`. | 100% auditable | Check verde en `test_curated_suites.py` |
| 42–48 s | Código abierto, método abierto y comunidad desde cero en FernanApps. | FernanApps · v1.0.0 | Cierre del canal |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Qué es lo primero que revisas cuando ves una tabla comparando modelos de IA: la metodología, el costo o el repo de prueba?"
- **Caption corto:** "Publicamos `docs/methodology.md`, `docs/adapters.md` y las suites curadas `android-kmp` y `typescript-node` en AgentFit v1.0.0."
- **Hashtags sugeridos:** `#FernanApps #IA #Benchmarks #OpenSource #Kotlin #TypeScript #Dev`
