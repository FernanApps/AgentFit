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

