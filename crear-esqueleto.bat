@echo off
setlocal
rem ==================================================================
rem  crear-esqueleto.bat
rem  Crea el esqueleto de proyecto: AGENTS.md, docs, hooks y checks.
rem  Uso:  crear-esqueleto.bat [carpeta-destino]
rem  Sin argumento usa la carpeta actual. No sobrescribe archivos.
rem  IMPORTANTE: guardar este archivo como UTF-8 SIN BOM.
rem ==================================================================

set "AF_TARGET=%~1"
if "%AF_TARGET%"=="" set "AF_TARGET=%CD%"
set "AF_SELF=%~f0"

if not exist "%AF_TARGET%" mkdir "%AF_TARGET%"
echo Creando esqueleto en: %AF_TARGET%

powershell -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $enc=New-Object System.Text.UTF8Encoding($false); $src=[IO.File]::ReadAllText($env:AF_SELF,$enc).Replace([string][char]13,''); $parts=[regex]::Split($src,'(?m)^::@@FILE '); for($i=1;$i -lt $parts.Length;$i++){ $p=$parts[$i]; $nl=$p.IndexOf([char]10); $rel=$p.Substring(0,$nl).Trim(); $body=$p.Substring($nl+1); $dest=Join-Path $env:AF_TARGET $rel; $dir=Split-Path $dest -Parent; if(-not (Test-Path $dir)){ New-Item -ItemType Directory -Path $dir -Force | Out-Null }; if(Test-Path $dest){ Write-Host ('  omitido, ya existe: '+$rel) } else { [IO.File]::WriteAllText($dest,$body,$enc); Write-Host ('  creado: '+$rel) } }"
if errorlevel 1 (
  echo Error al crear los archivos.
  exit /b 1
)

where git >nul 2>nul
if errorlevel 1 (
  echo Git no encontrado. Cuando lo instales ejecuta: git config core.hooksPath .githooks
  exit /b 0
)

if not exist "%AF_TARGET%\.git" git -C "%AF_TARGET%" init
git -C "%AF_TARGET%" config core.hooksPath .githooks
git -C "%AF_TARGET%" add .gitattributes .githooks scripts
git -C "%AF_TARGET%" update-index --chmod=+x .githooks/commit-msg .githooks/pre-commit scripts/setup-hooks.sh scripts/checks/run-all.sh scripts/checks/no-env-files.sh scripts/checks/no-secrets.sh scripts/checks/no-absolute-paths.sh scripts/checks/no-direct-logging.sh

echo.
echo Listo. Hooks activados y scripts marcados como ejecutables.
echo Siguientes pasos:
echo   1. Completa la Parte B de AGENTS.md
echo   2. Ajusta scripts/checks/no-direct-logging.sh segun la seccion B10
echo   3. Primer commit: chore(repo): inicializar desde skeleton
exit /b 0

::@@FILE AGENTS.md
# AGENTS.md — [NOMBRE DEL PROYECTO]

> Archivo canónico de reglas para agentes de código (Claude Code, Codex, OpenCode,
> Antigravity u otros) y para personas.
>
> - **Parte A:** reglas universales. No se editan por proyecto; una excepción se declara en B7.
> - **Parte B:** lo específico de este proyecto.
>
> Idioma:
> - **Código, identificadores y comentarios:** inglés.
> - **Textos visibles al usuario:** [español], siempre desde los archivos de textos (A3).
> - **Documentación (.md):** [español].
> - **Commits:** [español].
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

[1 a 3 frases: qué hace y para quién.]

Documentos de referencia:

- [Documento de requerimientos o diseño]

## B2. Tipo de proyecto y stack

- **Tipo:** [app móvil | web | backend/API | CLI | plugin | librería]
- **Capa de entrada:** [presentation | api | cli | modules]
- **Organización:** [capas en la raíz | por features]

| Capa | Elección |
|---|---|
| Lenguaje | |
| Framework / runtime | |
| Persistencia | |
| Build | |
| Tests | |
| Lint / formato | |

## B3. Estructura

    [árbol de carpetas principal, una línea de descripción por carpeta]

## B4. Fuentes únicas concretas

| Tipo | Archivo o carpeta |
|---|---|
| Wrapper de logging | [ej. src/core/logging/] |
| Textos y códigos de log | [ej. src/<módulo>/strings] |
| Textos de interfaz | |
| Configuración | |
| Tokens / tema | |
| Rutas / endpoints | |
| Datos críticos | |
| Punto de arranque | [ej. src/app/] |

## B5. Comandos

| Acción | Comando |
|---|---|
| Instalar | |
| Ejecutar | |
| Build | |
| Tests | |
| Lint | |
| Checks (stage) | `sh scripts/checks/run-all.sh` |
| Checks (todo el repo) | `CHECK_MODE=all sh scripts/checks/run-all.sh` |

## B6. Reglas propias del proyecto

[Reglas que solo aplican aquí: theming, límites de líneas distintos, restricciones de
plataforma, hitos que habilitan funcionalidades, etc.]

### Destinos de log por entorno

| Entorno | Nivel mínimo | Destinos |
|---|---|---|
| Desarrollo | debug | [consola] |
| Release | [warn] | [consola / archivo / servicio remoto] |

## B7. Excepciones a la Parte A

| Regla | Excepción | Motivo |
|---|---|---|
| | | |

## B8. Scopes de commit válidos

`[core]`, `[domain]`, `[data]`, `[ui]`, `[docs]`, `[deps]`, `[ci]` …

## B9. Definición de hecho adicional

[Requisitos propios: revisión visual en Android, build en varias configuraciones,
checks sobre el binario, etc.]

## B10. Configuración de checks

| Ajuste | Archivo | Valor en este proyecto |
|---|---|---|
| `SOURCE_DIR` | `scripts/checks/no-direct-logging.sh` | [src] |
| `ALLOWED` | `scripts/checks/no-direct-logging.sh` | [:(exclude)src/core/logging] |
| `FORBIDDEN` | `scripts/checks/no-direct-logging.sh` | [patrones del stack, ver docs/logging.md] |
| Patrones de secretos extra | `scripts/checks/no-secrets.sh` | [claves propias del proveedor] |

Checks propios agregados:

- [nombre-del-check.sh — qué regla verifica]

::@@FILE CLAUDE.md
# CLAUDE.md

@AGENTS.md

Este archivo existe solo para Claude Code. Todas las reglas viven en AGENTS.md:
no se agregan reglas aquí.

::@@FILE SESSION.md
# SESSION.md

> Estado vivo del proyecto. Breve. Se actualiza al completar un hito. No es un diario.

## Estado actual

- [Qué funciona hoy, verificado]

## En curso

- [Qué se está haciendo ahora]

## Decisiones recientes

- [AAAA-MM-DD] [Decisión en una línea] → docs/decisions/NNNN si aplica

## Verificado vs. pendiente de verificar

| Ítem | Estado | Cómo se verificó |
|---|---|---|
| | Verificado / Pendiente | |

## Excepciones vigentes

- [Excepción a una regla, con motivo y fecha]

## Siguiente paso

- [Una sola cosa concreta]

::@@FILE README.md
# [NOMBRE DEL PROYECTO]

[Una frase: qué hace y para quién.]

## Requisitos

- [Lenguaje / runtime y versión]
- [Herramientas necesarias]

## Instalación

    [comandos de instalación]

## Uso

    [comando principal]

## Desarrollo

- Reglas del proyecto: [AGENTS.md](AGENTS.md)
- Estado actual: [SESSION.md](SESSION.md)
- Comandos de build, tests y checks: sección B5 de AGENTS.md
- Activar hooks tras clonar: `sh scripts/setup-hooks.sh`

## Licencia

[MIT / Apache-2.0 / privada]

::@@FILE .gitignore
# Secretos (regla A2)
.env
.env.*
!.env.example

# Sistema operativo y editores
.DS_Store
Thumbs.db
.idea/
.vscode/*
!.vscode/extensions.json

# Dependencias y builds (ajustar al stack)
node_modules/
build/
dist/
out/
.gradle/
bin/
obj/
__pycache__/
.venv/
*.pyc

# Logs locales
*.log

::@@FILE .gitattributes
* text=auto
*.sh text eol=lf
.githooks/* text eol=lf
*.bat text eol=crlf
*.cmd text eol=crlf

::@@FILE .env.example
# Copia este archivo como .env y completa los valores.
# .env nunca se versiona (regla A2 de AGENTS.md).
#
# NOMBRE_VARIABLE=

::@@FILE docs/SKELETON.md
# Esqueleto de proyecto

Base común para todos los proyectos: reglas para agentes y personas, documentación
viva, hooks y checks automáticos.

## Qué contiene

    AGENTS.md                      reglas canónicas (Parte A universal + Parte B del proyecto)
    CLAUDE.md                      remite a AGENTS.md
    SESSION.md                     estado actual, decisiones, siguiente paso
    README.md                      presentación del proyecto
    .env.example                   variables sin valores reales
    .gitignore / .gitattributes
    docs/
      SKELETON.md                  este archivo
      logging.md                   guía del wrapper de logging por lenguaje
      decisions/0000-plantilla.md  plantilla de decisiones
      templates/MODULE-AGENTS.md   plantilla de AGENTS.md por módulo
    .githooks/
      commit-msg                   valida el formato del commit
      pre-commit                   corre los checks sobre lo que está en stage
    scripts/
      setup-hooks.sh               activa los hooks (macOS / Linux / Git Bash)
      checks/                      un script por regla verificable
    .github/workflows/checks.yml   corre los checks en la CI

## Uso en un proyecto nuevo

1. Crear el esqueleto con `crear-esqueleto.bat <carpeta>` o con "Use this template" en GitHub.
2. Si se clonó en macOS/Linux: `sh scripts/setup-hooks.sh`.
3. Completar la Parte B de AGENTS.md. Instrucción sugerida para el agente:

   > Completa la Parte B de AGENTS.md según este stack y estructura. No modifiques la
   > Parte A. Si alguna regla de la Parte A no aplica, propón la excepción en B7 con su
   > motivo. Configura scripts/checks/no-direct-logging.sh según B10.

4. Crear el wrapper de logging según `docs/logging.md`.
5. Primer commit: `chore(repo): inicializar desde skeleton`.

## Cómo funcionan los checks

- Cada script de `scripts/checks/` verifica una regla y termina con 0 (ok) o 1 (falla).
- `CHECK_MODE=staged` (por defecto, desde el hook): revisa solo lo que está en stage.
- `CHECK_MODE=all` (CI): revisa todos los archivos versionados.
- `run-all.sh` corre todos los checks excepto `lib.sh`.
- Los hooks se pueden saltar con `--no-verify`; por eso la CI corre los mismos checks y
  AGENTS.md lo prohíbe (A10).

## Windows

- Los hooks son scripts `sh`; Git para Windows los ejecuta con su propio Git Bash.
- Para correr checks a mano, usa Git Bash: `sh scripts/checks/run-all.sh`.
- `.gitattributes` fuerza finales de línea LF en los scripts para que funcionen en
  cualquier sistema.

## Cómo evoluciona el esqueleto

- Cuando una regla nueva aparece en dos o más proyectos, se sube a la Parte A del
  esqueleto.
- Cada cambio del esqueleto se anota en el historial de abajo.

## Historial del esqueleto

- 2026-12-08 — Versión inicial: reglas A1–A13, logging centralizado, arquitectura por
  capas/features, hooks de commit y checks base.

- 2026-12-08 — A4 ampliada: código y comentarios en inglés, política de comentarios y TODOs.

::@@FILE docs/logging.md
# Guía del wrapper de logging (regla A7)

Todo log del proyecto pasa por un único wrapper. Este documento define qué debe hacer
y muestra un ejemplo por lenguaje. Se adapta al stack; la interfaz conceptual es la misma.

## Interfaz conceptual

- `createLogger(scope)` → logger del módulo.
- `logger.debug | info | warn | error (message, context?)`
- `message` = `{ code, text }` que viene del archivo de textos del componente.
- `context` = pares clave-valor; las claves sensibles se redactan solas.
- `configureLogging({ sinks, minLevel })` → solo se llama en el punto de arranque.
- Destinos (sinks) intercambiables; en tests se usa un destino falso.

## Mensajes con código (archivo de textos del componente)

Cada componente define sus mensajes con código estable:

    AUTH-01   Inicio de sesión rechazado           (release)
    AUTH-D01  Token renovado (detalle de tiempos)  (solo desarrollo)

Los códigos no se renumeran ni se reutilizan. Si un mensaje muere, su código queda retirado.

## Patrones prohibidos por stack (para `no-direct-logging.sh`)

Deja en `FORBIDDEN` solo los de tu stack:

- **TypeScript / JavaScript / React Native:** `console\.(log|info|warn|error|debug|trace)\(`
- **Kotlin / Android:** `android\.util\.Log`, `(^|[^A-Za-z0-9_.])Log\.[vdiwe]\(`, `(^|[^A-Za-z0-9_.])println\(`
- **Java:** `System\.(out|err)\.`
- **Python:** `(^|[^A-Za-z0-9_.])print\(`, `(^|[^A-Za-z0-9_.])logging\.(debug|info|warning|error|critical|getLogger)\(`
- **Dart / Flutter:** `(^|[^A-Za-z0-9_.])print\(`, `debugPrint\(`
- **C# / .NET:** `Console\.Write`, `Debug\.WriteLine`, `\.Log(Trace|Debug|Information|Warning|Error|Critical)\(`
- **C++:** `std::(cout|cerr|clog)`, `OutputDebugString`, `printf\(` (si se usa para logs)

`ALLOWED` lista las rutas donde sí se permite el logger nativo (la carpeta del wrapper).

---

## TypeScript / React Native — `src/core/logging/logger.ts`

```ts
import { appConfig } from '../config';

export type LogLevel = 'debug' | 'info' | 'warn' | 'error';
export type LogContext = Readonly<Record<string, unknown>>;

export interface LogMessage {
  readonly code: string;
  readonly text: string;
}

export interface LogEntry {
  readonly level: LogLevel;
  readonly scope: string;
  readonly message: LogMessage;
  readonly context?: LogContext;
  readonly time: string;
}

export interface LogSink {
  write(entry: LogEntry): void;
}

type LogFn = (message: LogMessage, context?: LogContext) => void;

export interface Logger {
  readonly debug: LogFn;
  readonly info: LogFn;
  readonly warn: LogFn;
  readonly error: LogFn;
}

const LEVEL_ORDER: Record<LogLevel, number> = { debug: 0, info: 1, warn: 2, error: 3 };
const SENSITIVE_KEYS = ['password', 'token', 'authorization', 'secret', 'dni', 'location'];
const REDACTED = '[REDACTED]';

function redact(context?: LogContext): LogContext | undefined {
  if (!context) return undefined;
  const safe: Record<string, unknown> = {};
  for (const [key, value] of Object.entries(context)) {
    const sensitive = SENSITIVE_KEYS.some((s) => key.toLowerCase().includes(s));
    safe[key] = sensitive ? REDACTED : value;
  }
  return safe;
}

// Único lugar del proyecto donde se permite console.*
export const consoleSink: LogSink = {
  write(entry) {
    const line = `${entry.time} ${entry.level.toUpperCase()} [${entry.scope}] ${entry.message.code} ${entry.message.text}`;
    const extra = entry.context ?? '';
    if (entry.level === 'error') console.error(line, extra);
    else if (entry.level === 'warn') console.warn(line, extra);
    else console.log(line, extra);
  },
};

let sinks: readonly LogSink[] = [consoleSink];
let minLevel: LogLevel = appConfig.isDev ? 'debug' : 'warn';

export function configureLogging(options: { sinks?: readonly LogSink[]; minLevel?: LogLevel }): void {
  if (options.sinks) sinks = options.sinks;
  if (options.minLevel) minLevel = options.minLevel;
}

export function createLogger(scope: string): Logger {
  const at = (level: LogLevel): LogFn => (message, context) => {
    if (LEVEL_ORDER[level] < LEVEL_ORDER[minLevel]) return;
    const entry: LogEntry = {
      level,
      scope,
      message,
      context: redact(context),
      time: new Date().toISOString(),
    };
    for (const sink of sinks) sink.write(entry);
  };
  return { debug: at('debug'), info: at('info'), warn: at('warn'), error: at('error') };
}
```

Uso en un módulo:

```ts
// src/features/auth/strings.ts
export const authLog = {
  loginRejected: { code: 'AUTH-01', text: 'Inicio de sesión rechazado' },
} as const;

// src/features/auth/presentation/useLogin.ts
import { createLogger } from '@core/logging/logger';
import { authLog } from '../strings';

const log = createLogger('auth');
log.warn(authLog.loginRejected, { attempt: 3 });
```

---

## Kotlin / Android — `core/logging/`

```kotlin
package app.core.logging

enum class LogLevel { DEBUG, INFO, WARN, ERROR }

data class LogMessage(val code: String, val text: String)

data class LogEntry(
    val level: LogLevel,
    val scope: String,
    val message: LogMessage,
    val context: Map<String, Any?>,
    val timeMillis: Long,
)

fun interface LogSink {
    fun write(entry: LogEntry)
}

object Logging {
    private val sensitiveKeys = listOf("password", "token", "authorization", "secret", "dni", "location")

    @Volatile var sinks: List<LogSink> = emptyList()
    @Volatile var minLevel: LogLevel = LogLevel.WARN

    internal fun emit(level: LogLevel, scope: String, message: LogMessage, context: Map<String, Any?>) {
        if (level < minLevel) return
        val safe = context.mapValues { (key, value) ->
            if (sensitiveKeys.any { key.lowercase().contains(it) }) "[REDACTED]" else value
        }
        val entry = LogEntry(level, scope, message, safe, System.currentTimeMillis())
        sinks.forEach { it.write(entry) }
    }
}

class Logger(private val scope: String) {
    fun debug(message: LogMessage, context: Map<String, Any?> = emptyMap()) =
        Logging.emit(LogLevel.DEBUG, scope, message, context)
    fun info(message: LogMessage, context: Map<String, Any?> = emptyMap()) =
        Logging.emit(LogLevel.INFO, scope, message, context)
    fun warn(message: LogMessage, context: Map<String, Any?> = emptyMap()) =
        Logging.emit(LogLevel.WARN, scope, message, context)
    fun error(message: LogMessage, context: Map<String, Any?> = emptyMap()) =
        Logging.emit(LogLevel.ERROR, scope, message, context)
}
```

Destino Logcat (único lugar donde se permite `android.util.Log`):

```kotlin
package app.core.logging

object LogcatSink : LogSink {
    override fun write(entry: LogEntry) {
        val text = "${entry.message.code} ${entry.message.text} ${entry.context}"
        when (entry.level) {
            LogLevel.DEBUG -> android.util.Log.d(entry.scope, text)
            LogLevel.INFO -> android.util.Log.i(entry.scope, text)
            LogLevel.WARN -> android.util.Log.w(entry.scope, text)
            LogLevel.ERROR -> android.util.Log.e(entry.scope, text)
        }
    }
}
```

Configuración en el punto de arranque (requiere `buildConfig = true` en Gradle):

```kotlin
Logging.sinks = listOf(LogcatSink)
Logging.minLevel = if (BuildConfig.DEBUG) LogLevel.DEBUG else LogLevel.WARN
```

En KMP: `Logger`, `Logging` y `LogMessage` van en `commonMain`; los destinos y la
hora se resuelven por plataforma (`expect`/`actual` o inyectados desde el arranque).

---

## Python — `src/<paquete>/core/logging/logger.py`

```python
"""Wrapper de logging del proyecto (regla A7)."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

_ROOT = "app"  # nombre del paquete
_SENSITIVE = ("password", "token", "authorization", "secret", "api_key", "dni")


@dataclass(frozen=True)
class LogMessage:
    code: str
    text: str


def _redact(context: dict[str, Any]) -> dict[str, Any]:
    return {
        key: ("[REDACTED]" if any(s in key.lower() for s in _SENSITIVE) else value)
        for key, value in context.items()
    }


class _Formatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        base = super().format(record)
        context = getattr(record, "context", None)
        return f"{base} {context}" if context else base


class Logger:
    def __init__(self, scope: str) -> None:
        self._logger = logging.getLogger(f"{_ROOT}.{scope}")

    def _emit(self, level: int, message: LogMessage, context: dict[str, Any]) -> None:
        if not self._logger.isEnabledFor(level):
            return
        self._logger.log(level, "%s %s", message.code, message.text,
                         extra={"context": _redact(context)})

    def debug(self, message: LogMessage, **context: Any) -> None:
        self._emit(logging.DEBUG, message, context)

    def info(self, message: LogMessage, **context: Any) -> None:
        self._emit(logging.INFO, message, context)

    def warn(self, message: LogMessage, **context: Any) -> None:
        self._emit(logging.WARNING, message, context)

    def error(self, message: LogMessage, **context: Any) -> None:
        self._emit(logging.ERROR, message, context)


def configure(level: int = logging.WARNING) -> None:
    """Se llama solo desde el punto de arranque."""
    handler = logging.StreamHandler()
    handler.setFormatter(_Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    root = logging.getLogger(_ROOT)
    root.handlers[:] = [handler]
    root.setLevel(level)
    root.propagate = False


def get_logger(scope: str) -> Logger:
    return Logger(scope)
```

---

## C# / .NET — un archivo de log por componente

En .NET, `ILogger` ya es la abstracción y los destinos se configuran en el arranque.
El wrapper son clases con mensajes generados en compilación: cada clase es a la vez
el catálogo de mensajes del componente (A3) y su punto de log (A7).

```csharp
using Microsoft.Extensions.Logging;

namespace App.Core.Logging;

public static partial class AuthLog
{
    [LoggerMessage(EventId = 1001, Level = LogLevel.Warning,
        Message = "AUTH-01 Inicio de sesión rechazado (intento {Attempt})")]
    public static partial void LoginRejected(ILogger logger, int attempt);

    [LoggerMessage(EventId = 1002, Level = LogLevel.Debug,
        Message = "AUTH-D01 Token renovado en {ElapsedMs} ms")]
    public static partial void TokenRefreshed(ILogger logger, long elapsedMs);
}
```

Uso: `AuthLog.LoginRejected(_logger, attempt);`

- Prohibido llamar `_logger.LogWarning(...)` directo fuera de estas clases.
- Si las clases `*Log.cs` viven en cada módulo, agrega su ruta a `ALLOWED`.
- Nunca se definen parámetros con datos sensibles en estos métodos.

---

## C++ — macros de dos niveles

Patrón probado: los mensajes de desarrollo no existen en el binario de Release.

```cpp
// core/include/app/logger.hpp (esquema)
#pragma once

namespace app::log {
enum class Level { Info, Warn, Error };
struct Message { const char* code; const char* text; };

void write(Level level, const char* scope, const Message& message);  // sobrevive en Release
void write_dev(const char* scope, const char* format, ...);           // solo Debug
}  // namespace app::log

#define APP_LOG(level, scope, message) ::app::log::write((level), (scope), (message))

#ifdef NDEBUG
#  define APP_LOG_DEV(...) ((void)0)
#else
#  define APP_LOG_DEV(scope, ...) ::app::log::write_dev((scope), __VA_ARGS__)
#endif
```

- Los mensajes (`Message`) viven en el `strings.hpp` de cada componente: release arriba,
  `namespace dev` abajo.
- Como `APP_LOG_DEV` desaparece en Release con todos sus argumentos, se compilan ambas
  configuraciones antes de publicar.
- Se agrega un check sobre el binario que confirme que ningún texto de `dev` quedó en
  Release y que los códigos de Release sí están.

---

## Tests

- En tests se configura un destino falso que guarda las entradas en memoria.
- Se verifica:
  - que se registró el código esperado;
  - que el contexto sensible salió como `[REDACTED]`;
  - que en Release no se emiten mensajes de debug.

## Checklist del wrapper

- [ ] Niveles y nivel mínimo por entorno
- [ ] Mensajes con código desde el archivo de textos
- [ ] Contexto estructurado
- [ ] Redacción de claves sensibles
- [ ] Destinos intercambiables, configurados solo en el arranque
- [ ] Destino falso para tests
- [ ] Logs de desarrollo eliminados o desactivados en producción
- [ ] `no-direct-logging.sh` configurado con los patrones del stack

::@@FILE docs/decisions/0000-plantilla.md
# NNNN — [Título de la decisión]

- **Fecha:** AAAA-MM-DD
- **Estado:** propuesta | aceptada | reemplazada por NNNN

## Contexto

[Qué problema hay y qué restricciones existen.]

## Decisión

[Qué se decidió, en pocas líneas.]

## Alternativas descartadas

- [Alternativa] — [por qué no]

## Consecuencias

- [Qué se gana, qué se pierde, qué hay que vigilar]

::@@FILE docs/templates/MODULE-AGENTS.md
# AGENTS.md — módulo [nombre]

> Copiar este archivo como `AGENTS.md` dentro de la carpeta del módulo.

## Qué hace

[Una o dos frases.]

## Estado

- [x] [Lo verificado, y cómo]
- [ ] [Lo pendiente]

## Datos críticos verificados

| Dato | Valor o ubicación | Verificado contra | Fecha |
|---|---|---|---|
| | | [versión] | |

## Cómo se investigó o derivó

[Pasos para rehacerlo si algo cambia: herramientas, anclas, fuentes.]

## Mensajes de log del módulo

| Código | Nivel | Significado |
|---|---|---|
| [MOD-01] | [error] | |

## Reglas propias del módulo

[Solo si las hay.]

::@@FILE .githooks/commit-msg
#!/bin/sh
# Valida el mensaje de commit (regla A12 de AGENTS.md)

msg_file="$1"

# Primera línea real (sin comentarios ni líneas vacías)
subject=$(grep -v '^#' "$msg_file" | sed '/^[[:space:]]*$/d' | head -n 1)

# Merges y reverts generados por git se aceptan
case "$subject" in
  Merge*|Revert*) exit 0 ;;
esac

types='feat|fix|refactor|style|chore|docs|test|perf|build|ci'
pattern="^($types)(\([a-z0-9._-]+\))?!?: .+"

if ! printf '%s' "$subject" | grep -Eq "$pattern"; then
  echo "Commit rechazado: formato invalido." >&2
  echo "  Usa: tipo(scope): resumen" >&2
  echo "  Tipos: feat fix refactor style chore docs test perf build ci" >&2
  echo "  Recibido: $subject" >&2
  exit 1
fi

length=$(printf '%s' "$subject" | wc -m | tr -d ' ')
if [ "$length" -gt 120 ]; then
  echo "Commit rechazado: el asunto tiene $length caracteres (maximo 120)." >&2
  exit 1
fi

# Sin coautoria ni firmas de herramientas (coautores humanos si se permiten)
tools='claude|anthropic|openai|codex|copilot|gemini|opencode|antigravity|cursor|chatgpt|noreply@.*bot'
if grep -Eiq "^co-authored-by:.*($tools)" "$msg_file" \
   || grep -Eiq '^generated (with|by)' "$msg_file"; then
  echo "Commit rechazado: no se menciona coautoria de herramientas ni asistentes." >&2
  exit 1
fi

exit 0

::@@FILE .githooks/pre-commit
#!/bin/sh
# Corre los checks sobre los cambios en stage (regla A9 de AGENTS.md).
# Prohibido saltarlo con --no-verify (regla A10).
CHECK_MODE=staged sh scripts/checks/run-all.sh

::@@FILE scripts/setup-hooks.sh
#!/bin/sh
# Activa los hooks del repositorio. Correr una vez despues de clonar.
git config core.hooksPath .githooks
chmod +x .githooks/* scripts/*.sh scripts/checks/*.sh 2>/dev/null || true
echo "Hooks activados desde .githooks/"

::@@FILE scripts/checks/README.md
# Checks del proyecto

Un script por regla verificable (regla A9 de AGENTS.md).

## Convenciones

- Nombre: `no-<lo-que-prohibe>.sh` o `<lo-que-verifica>.sh`.
- Cargan `lib.sh` para trabajar igual en el hook y en la CI.
- Imprimen qué falló y por qué; terminan con 0 (ok) o 1 (falla).
- `run-all.sh` los ejecuta todos (excepto `lib.sh`).

## Modos

- `CHECK_MODE=staged` (por defecto): solo lo que está en stage. Lo usa el hook.
- `CHECK_MODE=all`: todos los archivos versionados. Lo usa la CI.

## Checks incluidos

| Script | Regla | Qué verifica |
|---|---|---|
| `no-env-files.sh` | A2 | Que no se versionen archivos `.env` reales |
| `no-secrets.sh` | A2, A7 | Patrones típicos de claves y llaves privadas |
| `no-absolute-paths.sh` | A2 | Rutas absolutas de máquinas personales |
| `no-direct-logging.sh` | A7 | Logs directos fuera del wrapper (configurar según B10) |

## Agregar un check

1. Crear `scripts/checks/<nombre>.sh` con esta base:

   ```sh
   #!/bin/sh
   # <nombre>.sh — regla AX: <qué verifica>
   . "$(dirname "$0")/lib.sh"

   hits=$(lines_to_check src | grep -E 'PATRON')
   if [ -n "$hits" ]; then
     echo "Regla AX: <explicación>" >&2
     echo "$hits" >&2
     exit 1
   fi
   exit 0
   ```

2. Marcarlo ejecutable: `git update-index --chmod=+x scripts/checks/<nombre>.sh`.
3. Anotarlo en la sección B10 de AGENTS.md.

::@@FILE scripts/checks/lib.sh
# Funciones compartidas por los checks. Se carga con:  . "$(dirname "$0")/lib.sh"
#
# CHECK_MODE=staged  (por defecto, desde el hook): revisa solo lo que esta en stage
# CHECK_MODE=all     (CI): revisa todos los archivos versionados

CHECK_MODE="${CHECK_MODE:-staged}"

# Imprime las lineas a revisar. Argumentos: pathspecs (por defecto ".").
# Los hooks y los checks se excluyen siempre: contienen los patrones que buscan.
lines_to_check() {
  [ $# -eq 0 ] && set -- .
  if [ "$CHECK_MODE" = "all" ]; then
    git grep -I -n -e '' -- "$@" ':(exclude).githooks' ':(exclude)scripts/checks'
  else
    git diff --cached -U0 --diff-filter=ACM -- "$@" ':(exclude).githooks' ':(exclude)scripts/checks' \
      | grep '^+' | grep -v '^+++'
  fi
}

# Imprime los archivos a revisar.
files_to_check() {
  if [ "$CHECK_MODE" = "all" ]; then
    git ls-files
  else
    git diff --cached --name-only --diff-filter=ACM
  fi
}

::@@FILE scripts/checks/run-all.sh
#!/bin/sh
# Corre todos los checks.
#   Hook: CHECK_MODE=staged sh scripts/checks/run-all.sh
#   CI:   CHECK_MODE=all sh scripts/checks/run-all.sh

dir="$(dirname "$0")"
fail=0
echo "Checks (modo: ${CHECK_MODE:-staged})"

for check in "$dir"/*.sh; do
  name=$(basename "$check")
  case "$name" in
    run-all.sh|lib.sh) continue ;;
  esac
  if ! sh "$check"; then
    echo "  -> fallo: $name" >&2
    fail=1
  fi
done

exit $fail

::@@FILE scripts/checks/no-env-files.sh
#!/bin/sh
# no-env-files.sh — regla A2: no se versionan archivos .env reales
. "$(dirname "$0")/lib.sh"

bad=$(files_to_check | grep -E '(^|/)\.env($|\.)' | grep -Ev '\.env\.(example|sample)$')
if [ -n "$bad" ]; then
  echo "Regla A2: no se versionan archivos .env:" >&2
  echo "$bad" >&2
  exit 1
fi
exit 0

::@@FILE scripts/checks/no-secrets.sh
#!/bin/sh
# no-secrets.sh — reglas A2 y A7: patrones tipicos de secretos
. "$(dirname "$0")/lib.sh"

# Agrega patrones propios del proyecto al final (ver B10 de AGENTS.md)
PATTERN='AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{30,}|xox[baprs]-[A-Za-z0-9-]{10,}'

hits=$(lines_to_check | grep -E "$PATTERN")
if [ -n "$hits" ]; then
  echo "Regla A2: posible secreto en el cambio. Revisa antes de commitear:" >&2
  echo "$hits" >&2
  exit 1
fi
exit 0

::@@FILE scripts/checks/no-absolute-paths.sh
#!/bin/sh
# no-absolute-paths.sh — regla A2: sin rutas absolutas de maquinas personales
. "$(dirname "$0")/lib.sh"

PATTERN='[A-Za-z]:\\Users\\|/Users/[A-Za-z]|/home/[A-Za-z]'

hits=$(lines_to_check | grep -E "$PATTERN")
if [ -n "$hits" ]; then
  echo "Regla A2: ruta absoluta de maquina personal:" >&2
  echo "$hits" >&2
  exit 1
fi
exit 0

::@@FILE scripts/checks/no-direct-logging.sh
#!/bin/sh
# no-direct-logging.sh — regla A7: todo log pasa por el wrapper.
# Configurar las tres variables segun la seccion B10 de AGENTS.md.
. "$(dirname "$0")/lib.sh"
set -f

# Carpeta del codigo fuente. Si no existe, el check no aplica.
SOURCE_DIR="src"

# Rutas donde SI se permite el logger nativo (el wrapper). Separadas por espacio.
ALLOWED=":(exclude)src/core/logging"

# Patrones prohibidos. Deja solo los de tu stack (lista en docs/logging.md).
FORBIDDEN='console\.(log|info|warn|error|debug|trace)\(|(^|[^A-Za-z0-9_.])print\(|(^|[^A-Za-z0-9_.])println\(|debugPrint\(|android\.util\.Log|(^|[^A-Za-z0-9_.])Log\.[vdiwe]\(|System\.(out|err)\.|std::(cout|cerr|clog)|Console\.Write|Debug\.WriteLine|OutputDebugString'

[ -d "$SOURCE_DIR" ] || exit 0

hits=$(lines_to_check "$SOURCE_DIR" $ALLOWED | grep -E "$FORBIDDEN")
if [ -n "$hits" ]; then
  echo "Regla A7: log directo fuera del wrapper. Usa el logger del proyecto:" >&2
  echo "$hits" >&2
  exit 1
fi
exit 0

::@@FILE .github/workflows/checks.yml
name: checks

on:
  push:
  pull_request:

jobs:
  checks:
    runs-on: ubuntu-latest
    steps:
      # Regla A8: fijar la version (o el SHA) vigente de la accion
      - uses: actions/checkout@v4
      - name: Checks del repositorio
        run: CHECK_MODE=all sh scripts/checks/run-all.sh