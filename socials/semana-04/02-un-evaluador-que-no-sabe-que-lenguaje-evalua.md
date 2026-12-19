# 02 — Diseñamos un evaluador de IA que NO sabe qué lenguaje está evaluando

- **Semana:** Semana 04
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–55 s)
- **Objetivo:** Explicar arquitectura limpia y adaptadores por stack (Python, Gradle/Kotlin y npm/TypeScript)
- **Evidencia real del repo:** `src/agentfit/features/adapters/` (`base.py`, `registry.py`, `python_pytest.py`, `gradle.py`, `npm.py`), `tests/features/adapters/` (15 passed, 89 tests totales pasando)

## Gancho (0–3 s)
> "Esta semana hicimos que AgentFit soporte Python, Kotlin/Android y TypeScript... sin cambiar ni una línea del motor central."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Hasta ayer AgentFit solo entendía proyectos Python con pytest. Hoy ya soporta Python, Gradle y npm. | Python + Gradle + npm | Iconos de Python, Kotlin/Gradle y TypeScript conectándose a AgentFit |
| 3–15 s | ¿El truco? El núcleo de AgentFit tiene prohibido saber qué lenguaje evalúa. Minería, validación y ejecución solo hablan con un contrato común: `StackAdapter`. | Núcleo agnóstico al stack | Diagrama limpio: `mine / validate / run` → `StackAdapter` → 3 adaptadores |
| 15–30 s | Cada adaptador sabe detectar su repo, compilar, correr tests y parsear resultados: pytest para Python, reportes JUnit XML para Gradle y salida Jest, Vitest o TAP para npm. | Autodetección `--adapter auto` | Terminal mostrando `agentfit mine --adapter auto` detectando `build.gradle.kts` o `package.json` |
| 30–42 s | Además, cada adaptador trae sus propios patrones de trampas — como `@Ignore` en Kotlin o `.skip(` en TypeScript — para atrapar agentes tramposos en cualquier stack. | Trampas por lenguaje | Lista visual: `pytest.skip`, `@Ignore`, `it.skip` |
| 42–52 s | 89 tests pasando, mypy en modo estricto y cero dependencias externas. Siguiente parada: estadística real con intervalos de confianza y reporte HTML. | 89 tests · mypy strict · 0 deps | Consola con `89 passed` y adelanto de Semana 05 |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Qué stack deberíamos agregar después de Python, Gradle y npm: .NET, Go o Rust?"
- **Caption corto:** "Arquitectura agnóstica al stack: conectamos Python, Gradle (Kotlin/Android) y npm (TypeScript/Node) a AgentFit con autodetección y 89 tests pasando."
- **Hashtags sugeridos:** `#FernanApps #ArquitecturaDeSoftware #IA #AgentesIA #Kotlin #TypeScript #Python #Dev`
