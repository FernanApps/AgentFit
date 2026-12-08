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

