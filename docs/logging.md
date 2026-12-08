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

