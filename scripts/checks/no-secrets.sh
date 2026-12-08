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

