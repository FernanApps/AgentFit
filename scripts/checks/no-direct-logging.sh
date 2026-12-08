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

