# 02 — Probé un agente de IA y se salió de su carpeta (por qué usamos Docker)

- **Semana:** Semana 01
- **Formato:** TikTok / YouTube Shorts (vertical 9:16, 45–50 s)
- **Objetivo:** Mostrar un hallazgo real de seguridad ocurrido en la Semana 1 y explicar por qué el aislamiento con Docker es obligatorio.
- **Evidencia real del repo:** prueba de permisos con OpenCode v2.4.1 (`src/agentfit/features/execution/AGENTS.md`, `docker/opencode-python/Dockerfile`).

## Gancho (0–3 s)
> "Le prohibí a un agente de IA tocar archivos fuera de su carpeta… y los creó igual."

## Guion por escenas (listo para Remotion / edición con IA)

| Tiempo | Narración (voz) | Texto en pantalla | Visual / escena sugerida |
|---|---|---|---|
| 0–3 s | Le prohibí a un agente de IA tocar archivos fuera de su carpeta… y los creó igual. | **Le dije NO… y lo hizo igual** | Alerta roja animada + icono de archivo saltando fuera de una carpeta. |
| 3–14 s | Esta semana en AgentFit probé configurar reglas de bloqueo en un agente de código antes de correr evaluaciones automáticas en mi PC. | **Prueba real · 4 configuraciones** | Tabla animada en Remotion con 4 filas: todas en rojo (`shell=True`, `fuera=True`). |
| 14–27 s | En las 4 pruebas —incluso quitando el modo automático— el agente ejecutó comandos de consola y escribió un archivo en la carpeta padre. | **Reglas de texto ≠ Seguridad real** | Zoom a `escritura_fuera = True`. |
| 27–40 s | Lección clave de ingeniería de IA: nunca confíes solo en flags o instrucciones. Metimos al agente en un contenedor Docker sin acceso a tu sistema y sin historial de git. | **Sandbox Docker · Sin `.git` · Sin acceso a tu PC** | Animación de caja cerrada (contenedor) aislando al agente del resto del equipo. |
| 40–48 s | En el siguiente video te muestro cómo atrapamos a un agente intentando hacer trampa en los tests. | **Próximo: agentes tramposos · FernanApps** | Cierre rápido con marca FernanApps. |

## CTA para la comunidad (FernanApps)
- **Pregunta para comentarios:** "¿Corres agentes de IA directo en tu PC o los metes en Docker?"
- **Caption corto:** "Lección real construyendo AgentFit: las reglas de configuración no bastan para frenar a un agente de código. Por eso lo metimos en Docker. #FernanApps"
- **Hashtags sugeridos:** `#FernanApps #Ciberseguridad #Docker #AgentesIA #Programacion #Dev`
