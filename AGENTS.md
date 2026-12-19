# AGENTS.md — AgentFit

> Archivo canónico de reglas para agentes de código (Claude Code, Codex, OpenCode,
> Antigravity u otros) y para personas.
>
> - **Parte A:** reglas universales. No se editan por proyecto; una excepción se declara en B7.
> - **Parte B:** lo específico de este proyecto.
>
> Idioma:
> - **Código, identificadores y comentarios:** inglés.
> - **Textos visibles al usuario:** español, siempre desde los archivos de textos (A3).
> - **Documentación (.md):** español.
> - **Commits:** español.
>
> Si una herramienta exige otro nombre de archivo (CLAUDE.md u otro), ese archivo solo
> remite aquí. Las reglas viven en este archivo.

---

# PARTE A — Reglas universales

## A1. Antes de trabajar

1. Leer este archivo, `SESSION.md` y el `AGENTS.md` del módulo que se va a tocar.
2. Si la tarea toca reglas de negocio, leer los documentos listados en B1.
3. Si se va a escribir un log, leer `docs/logging.md`.
4. Si una regla obliga a rehacer algo ya hecho, se rehace. Las reglas no se negocian
   por conveniencia.

## A2. Cero hardcoding: cada valor tiene una única fuente

| Tipo de valor | Dónde vive |
|---|---|
| Textos visibles y etiquetas accesibles | Archivo de textos de su componente (A3) |
| Mensajes de log y sus códigos | Archivo de textos de su componente (A3, A7) |
| Configuración, URLs, flags | Módulo de configuración en `core` + variables de entorno |
| Secretos, claves, tokens | `.env` local; nunca en código, commits, capturas ni logs |
| Números y literales con significado | Constantes con nombre |
| Colores, tipografía, medidas, espaciado | Tokens del sistema de diseño |
| Rutas de navegación, endpoints, assets | Su archivo central en `core` (B4) |
| Datos críticos o sensibles del dominio | Un solo módulo responsable (B4) |

- Si un literal aparece dos veces, es una constante con nombre.
- Ninguna ruta absoluta ni rutas de la máquina de nadie.
- Las diferencias de comportamiento se expresan con parámetros o configuración,
  nunca copiando código.

## A3. Textos por componente, no uno global

- Cada componente o módulo tiene su propio archivo de textos.
- Lo único compartido es lo verdaderamente común ("sí", "no", "(vacío)"), en `core`.
- Agregar un módulo nunca obliga a tocar el archivo de textos de otro.
- No son "textos" y viven junto a su lógica: datos del mecanismo, formatos de
  protocolo y criterios de detección.

## A4. Código: idioma, tamaño y comentarios

### Idioma
- Todo el código va en inglés: nombres de variables, funciones, clases, archivos,
  carpetas y comentarios.
- Los textos que ve el usuario no van en el código: viven en los archivos de textos
  (A3), en el idioma del producto.

### Tamaño y responsabilidad
- Máximo ~300 líneas por archivo y ~50 por función, salvo límites propios en B6.
- Un archivo = una responsabilidad. Se parte por responsabilidad, no por número de línea.
- Excepciones (código generado, tablas) se declaran en B7 con su motivo.

### Nombres que se explican solos
- El primer recurso para que el código se entienda son buenos nombres y funciones
  cortas, no comentarios.
- Si una función necesita un comentario para entender qué hace, primero se intenta
  renombrar o partir.

### Comentarios: pocos y solo cuando aportan
Se comenta únicamente cuando el código no puede explicarse solo:
- lógica compleja o un algoritmo no evidente;
- el **por qué** de una decisión que parece extraña (workaround, límite de una
  plataforma, bug de una librería, requisito externo);
- datos con origen especial (offsets, valores de un protocolo, constantes verificadas
  contra una versión);
- efectos secundarios o condiciones que no se ven en la firma (hilos, orden de llamada,
  estado global).

Prohibido:
- comentarios que repiten lo que el código ya dice;
- código comentado (para eso está git);
- comentarios desactualizados: si cambia el código, el comentario se actualiza o se
  borra. Un comentario falso es un bug.

Opcional: un doc comment breve (KDoc, TSDoc, docstring, XML doc) en contratos públicos
cuando el nombre no basta.

### TODO
- Formato: `TODO(scope): what is missing and why`.
- Sin TODOs sueltos sin contexto. Si es trabajo real, va a `SESSION.md` o a un issue.

## A5. Arquitectura

### Capas

| Capa | Contiene | Nunca contiene |
|---|---|---|
| core | Wrapper de logging, configuración, textos comunes, tema/tokens, rutas, utilidades | Reglas de negocio |
| domain | Entidades, contratos, casos de uso con lógica real | Frameworks, red, base de datos, UI |
| data | Implementaciones de contratos: API, base de datos, almacenamiento, mapeadores | Lógica de negocio, UI |
| entrada | Pantallas, controladores HTTP, comandos CLI o API pública | Acceso directo a datos |

La capa de entrada se nombra según el tipo de proyecto (B2): `presentation`, `api`,
`cli` o `modules`.

### Dependencias

- La capa de entrada y `data` dependen de `domain`. `domain` no depende de nadie.
- Todas las capas pueden usar `core`.
- Las features no se importan entre sí; lo compartido sube a `core` o a un dominio común.

### Organización

- Proyecto pequeño: capas en la raíz de `src/`.
- Proyecto mediano o grande: `src/features/<feature>/{domain,data,<entrada>}` + `src/core`.
- Se migra a features al pasar de ~5 features o cuando una capa sea difícil de navegar.
  La migración se registra en `docs/decisions/`.

### Punto de arranque

- `app/` (o `main`) conecta implementaciones con contratos, configura los destinos de
  log y carga la configuración. Es el único lugar que conoce todas las piezas.

### Pragmatismo

- Sin casos de uso que solo reenvían datos.
- Interfaces solo en fronteras que cambian: red, base de datos, servicios externos, logging.
- Lo de `core` usado por una sola feature vuelve a esa feature.

## A6. Todo dato externo se valida

- Lo que viene de afuera (red, archivos, usuario, licencias, otra versión) se valida al
  entrar y al usarse.
- El parser es todo-o-nada: un dato conocido mal formado invalida el conjunto.
- Un dato malo apaga esa funcionalidad con un motivo en el log. Nunca tumba la aplicación.
- Ante la duda se falla cerrado: "no pude verificar" no es "todo está bien".

## A7. Logging centralizado: siempre a través del wrapper

**Regla principal:** todo log pasa por el wrapper de logging definido en B4. Está
prohibido llamar directamente al logger del lenguaje o framework fuera del wrapper
(`console.*`, `print`, `println`, `android.util.Log`, `System.out`, `std::cout`,
`Console.Write`, `Debug.WriteLine`, `OutputDebugString`, `logging.*` directo, etc.).
Guía y ejemplos por lenguaje en `docs/logging.md`.

### Qué resuelve el wrapper (y solo él)

1. **Niveles:** `debug`, `info`, `warn`, `error`.
2. **Entorno:** en producción no existen los logs de desarrollo. Se eliminan en
   compilación cuando el lenguaje lo permite; si no, se desactivan por configuración.
3. **Códigos estables:** cada mensaje relevante lleva un código por componente
   (`AUTH-01`, `SYNC-03`). No se renumeran ni se reutilizan.
4. **Textos centralizados:** el wrapper recibe mensajes del archivo de textos del
   componente (código + texto), nunca literales sueltos.
5. **Contexto estructurado:** datos extra como pares clave-valor, no concatenados.
6. **Redacción automática:** claves sensibles (password, token, authorization, secret,
   dni, location…) se reemplazan por `[REDACTED]` antes de escribir.
7. **Destinos intercambiables:** consola, archivo o servicio remoto. Cambiar de destino
   solo toca el wrapper y el punto de arranque.
8. **Ámbito:** cada módulo pide su logger con su nombre (`createLogger("auth")`).
9. **Testeable:** en tests se inyecta un destino falso para verificar qué se registró.

### Dos niveles donde importa a soporte

- **Release:** código estable + frase corta.
- **Desarrollo:** detalle técnico (direcciones, conteos, datos ya redactados).
- Donde algo le importa a soporte (un fallo, una etapa que cambia el resultado) van los
  dos juntos. El diagnóstico puro va solo en desarrollo.

### Nunca se registra

Secretos, tokens, credenciales, documentos de identidad, ubicación ni contenido
sensible, aunque exista la redacción automática. La redacción es la red de seguridad,
no el permiso.

### Salida al usuario no es log

Lo que una CLI o una UI muestra al usuario va por su propio módulo de salida (también
centralizado), nunca por `print` o `console` sueltos.

### Si el wrapper no alcanza

Se amplía el wrapper y se documenta. Nunca se esquiva con una llamada directa.

Lo verifica `scripts/checks/no-direct-logging.sh`.

## A8. Dependencias y cadena de suministro

- Versiones exactas: prohibidos rangos (`^`, `~`, `*`), `latest` y URLs sin commit fijo.
- El lockfile es obligatorio, se versiona y no se edita a mano.
- Antes de agregar un paquete se revisan necesidad real, mantenimiento, procedencia,
  licencia, scripts de instalación y compatibilidad con el stack.
- Prohibidos los auto-fix forzados, actualizadores automáticos y upgrades masivos sin
  revisar diff y changelog.
- Se prefiere lo que ya ofrece el stack antes que una dependencia pequeña.

## A9. Las reglas importantes se verifican con código

- Toda regla verificable tiene un script en `scripts/checks/`.
- El hook `pre-commit` corre los checks sobre lo que está en stage; la CI los corre
  sobre todo el repositorio (`CHECK_MODE=all`).
- Se verifica sobre el resultado (build, binario, bundle), no sobre la intención
  (flags, `#ifdef`, comentarios).
- Un check también comprueba lo contrario: que lo que debe estar, esté. Un check que
  nunca puede fallar no prueba nada.

## A10. Reglas para agentes de código

1. **No ampliar el alcance.** Solo se toca lo que pide la tarea. Lo que se detecte fuera
   de alcance se reporta, no se arregla en silencio.
2. **Nunca se modifican tests ni checks para que "pasen".** Prohibido borrar, saltar o
   desactivar tests, lints o verificaciones. Si un test parece incorrecto, se explica y
   se pregunta.
3. **No se agregan dependencias sin aprobación explícita** (A8).
4. **No se toca nada fuera de este repositorio**, incluidos proyectos originales de los
   que se copió código.
5. **No se inventan APIs, versiones ni comandos.** Se verifican en el código, la
   documentación instalada o la documentación oficial.
6. **Ante ambigüedad:** preguntar, o declarar el supuesto tomado al inicio de la respuesta.
7. **Cambios pequeños y revisables.** Un cambio lógico por commit.
8. **Al terminar, informar** qué se hizo, qué se verificó (con qué comando) y qué quedó
   sin verificar.
9. **Secretos:** nunca se leen, imprimen ni copian valores de `.env` en respuestas, logs
   o commits.
10. **Todo log usa el wrapper (A7).** Si un mensaje no existe en el archivo de textos,
    se agrega ahí primero con su código; después se usa.
11. **Prohibido `git commit --no-verify`** o cualquier forma de saltarse los hooks.

## A11. Documentación viva

- **`SESSION.md`:** estado actual, decisiones recientes y siguiente paso. Breve; no es
  un diario. Se actualiza al completar un hito.
- **`AGENTS.md` por módulo** (plantilla en `docs/templates/MODULE-AGENTS.md`):
  - qué hace y en qué estado está;
  - datos críticos verificados, con la versión contra la que se verificaron;
  - cómo se investigó o derivó, para poder rehacerlo.
- **Decisiones importantes** en `docs/decisions/NNNN-titulo.md` (plantilla `0000`).

## A12. Commits

- Formato Conventional Commits: `tipo(scope): resumen`.
- Tipos: `feat`, `fix`, `refactor`, `style`, `chore`, `docs`, `test`, `perf`, `build`, `ci`.
- `scope` en minúsculas = módulo o área afectada (lista válida en B8).
- Asunto en una línea, en imperativo, máximo 120 caracteres.
- El cuerpo (opcional) explica por qué, no qué; el qué está en el diff.
- Un cambio lógico por commit.
- Cambios que rompen compatibilidad: `tipo(scope)!: resumen` y explicación en el cuerpo.
- No se mencionan herramientas, asistentes ni coautoría automática.
- Lo valida `.githooks/commit-msg`.

## A13. Definición de hecho (general)

Una tarea está terminada cuando:

1. Compila sin errores ni advertencias relevantes.
2. Tests y `scripts/checks/` pasan.
3. No hay hardcoding nuevo (A2) y los textos están en su fuente (A3).
4. Ningún log directo fuera del wrapper (A7).
5. Código y comentarios en inglés; sin código comentado ni comentarios que repitan el código.
6. Si es UI: estados de carga, error, vacío y éxito resueltos; accesibilidad básica
   verificada.
7. La documentación del módulo y `SESSION.md` están actualizados si cambió algo relevante.
8. El commit cumple A12.

Los requisitos adicionales del proyecto están en B9.

---

# PARTE B — Este proyecto

## B1. Qué es

AgentFit es una herramienta CLI open source en Python que evalúa agentes de código sobre
tareas minadas del historial real de git de tu repositorio. Mide confiabilidad (`pass^k`),
costo por tarea resuelta, trampas (reward hacking), seguridad y optimización automática de
configuración (harness), pensada para desarrolladores, equipos e investigadores.

Documentos de referencia:

- [PLAN.md](PLAN.md) — visión, arquitectura, módulos y roadmap de 12 semanas
- [docs/decisions/](docs/decisions/) — registro de decisiones de arquitectura

## B2. Tipo de proyecto y stack

- **Tipo:** CLI
- **Capa de entrada:** `cli`
- **Organización:** por features (progresiva: `core/` + `app/` y `features/<feature>/{domain,data,cli}` conforme se implementen)

| Capa | Elección |
|---|---|
| Lenguaje | Python 3.11.9 (`.python-version`; `requires-python = ">=3.11"`) |
| Framework / runtime | CPython + `uv` 0.12.5 (`argparse` de la librería estándar) |
| Persistencia | Archivos JSON / JSONL (YAML pendiente de aprobación de `PyYAML`) |
| Build | `uv` + `uv_build==0.12.5` |
| Tests | `pytest==9.2.0` (compatible con `unittest` de la librería estándar) |
| Lint / formato | `ruff==0.17.6` y `mypy==2.4.1` (`strict = true`) |

## B3. Estructura

    src/agentfit/
      core/                 logging centralizado, configuración fail-closed, salida CLI, textos comunes
      app/                  punto de arranque, wiring de configuración/logging y CLI
      features/             módulos del dominio organizados por feature (creados al implementarse)
    tests/                  tests unitarios e integración con agente falso
    docs/                   decisiones arquitectónicas, guías y plantillas
    scripts/                hooks y checks verificables (A9)
    .githooks/              hooks de commit-msg y pre-commit

## B4. Fuentes únicas concretas

| Tipo | Archivo o carpeta |
|---|---|
| Wrapper de logging | `src/agentfit/core/logging/` |
| Textos y códigos de log | `strings.py` de cada módulo (`src/agentfit/app/strings.py`, etc.) |
| Textos de interfaz | `strings.py` de cada módulo + `src/agentfit/core/strings.py` (comunes) |
| Salida al usuario | `src/agentfit/core/output/` |
| Configuración | `src/agentfit/core/config.py` + `.env.example` |
| Tokens / tema | No aplica (herramienta CLI) |
| Rutas / endpoints | No aplica aún |
| Datos críticos | `src/agentfit/core/logging/redaction.py` (claves sensibles) |
| Punto de arranque | `src/agentfit/app/main.py` |

## B5. Comandos

| Acción | Comando |
|---|---|
| Instalar | `uv sync` |
| Ejecutar | `uv run agentfit --help` |
| Build | `uv build` |
| Tests | `uv run pytest` |
| Lint | `uv run ruff check .` · `uv run ruff format --check .` · `uv run mypy` |
| Checks (stage) | `sh scripts/checks/run-all.sh` (en Git Bash en Windows) |
| Checks (todo el repo) | `CHECK_MODE=all sh scripts/checks/run-all.sh` (en Git Bash en Windows) |

## B6. Reglas propias del proyecto

- **Canarios en lugar de secretos reales:** toda prueba de seguridad usa valores falsos únicos (canarios), nunca credenciales reales.
- **Topes de gasto obligatorios:** toda ejecución de agentes exige límites explícitos de tiempo, pasos y costo.
- **Red restringida por defecto:** en sandbox solo se permite salida hacia la API del modelo; cualquier otro intento se bloquea y se registra.
- **Nada se fusiona solo:** el modo fábrica abre Pull Requests y nunca hace merge automático sin permiso explícito.
- **Coordinación determinista:** el orden de ejecución, los reintentos y los límites los decide el código, nunca un modelo.
- **Agnóstico al stack:** ningún módulo del núcleo conoce el lenguaje del repositorio evaluado; todo lo específico vive en adaptadores.
- **Documentación semanal en redes (`fernanapps-socials`):** al cerrar cada semana del roadmap (`PLAN.md`), se debe invocar obligatoriamente el skill `.agents/skills/fernanapps-socials/SKILL.md` para documentar el avance real con evidencia del repo en `socials/semana-NN/` y actualizar `socials/README.md`.

### Destinos de log por entorno

| Entorno | Nivel mínimo | Destinos |
|---|---|---|
| Desarrollo | `debug` | `stderr` (`StderrSink`) |
| Release | `warn` | `stderr` (`StderrSink`) |

## B7. Excepciones a la Parte A

| Regla | Excepción | Motivo |
|---|---|---|
| A13.6 | No aplica validación de UI gráfica ni accesibilidad visual | AgentFit es una CLI; los estados de error y vacío se resuelven con mensajes claros vía `src/agentfit/core/output/` |

## B8. Scopes de commit válidos

`core`, `app`, `cli`, `mining`, `execution`, `recorder`, `grading`, `stats`, `detectors`,
`harness`, `security`, `router`, `factory`, `report`, `adapters`, `suites`, `docs`,
`plan`, `license`, `deps`, `ci`, `checks`, `repo`, `test`.

## B9. Definición de hecho adicional

- `uv build` genera sdist y wheel sin errores, incluyendo `LICENSE` y `NOTICE`.
- `uv run pytest` pasa completo.
- `uv run ruff check .`, `uv run ruff format --check .` y `uv run mypy` pasan sin errores.
- `CHECK_MODE=all sh scripts/checks/run-all.sh` pasa sin errores.
- `uv run agentfit --version` imprime la versión declarada en `pyproject.toml`.
- Al cerrar una semana del roadmap: existen 2–3 guiones reales en `socials/semana-NN/` generados con `fernanapps-socials` e indexados en `socials/README.md` (sin secretos ni rutas personales).

## B10. Configuración de checks

| Ajuste | Archivo | Valor en este proyecto |
|---|---|---|
| `SOURCE_DIR` | `scripts/checks/no-direct-logging.sh` | `src` |
| `ALLOWED` | `scripts/checks/no-direct-logging.sh` | `:(exclude)src/agentfit/core/logging :(exclude)src/agentfit/core/output` |
| `FORBIDDEN` | `scripts/checks/no-direct-logging.sh` | `(^\|[^A-Za-z0-9_.])print\(\|(^\|[^A-Za-z0-9_.])logging\.(debug\|info\|warning\|error\|critical\|getLogger\|basicConfig)\(\|sys\.(stdout\|stderr)\.write` |
| Patrones de secretos extra | `scripts/checks/no-secrets.sh` | Base del skeleton (se ampliará al integrar proveedores) |

Checks propios agregados:

- Ninguno todavía.

