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

