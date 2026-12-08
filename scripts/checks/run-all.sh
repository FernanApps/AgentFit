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

