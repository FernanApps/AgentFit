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

