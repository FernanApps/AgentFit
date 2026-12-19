# Suites curadas de referencia (`suites/`)

Además de minar tareas automáticamente desde el historial de git de cualquier repositorio,
AgentFit incluye suites curadas de referencia para establecer una línea base reproducible
por stack:

- [android-kmp/suite.json](android-kmp/suite.json) — Kotlin / Android / Kotlin Multiplatform (`gradle`)
- [typescript-node/suite.json](typescript-node/suite.json) — TypeScript / Node.js (`npm`)

## Reglas de higiene anti-contaminación

1. Cada suite declara fecha de creación, adaptador, categoría y dificultad por tarea.
2. Ninguna tarea contiene rutas absolutas, credenciales ni código propietario.
3. Para detectar memorización futura de modelos, se recomienda mantener un subconjunto
   privado local fuera del repositorio público (ver [docs/methodology.md](../docs/methodology.md)).
