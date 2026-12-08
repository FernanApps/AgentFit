#!/bin/sh
# Activa los hooks del repositorio. Correr una vez despues de clonar.
git config core.hooksPath .githooks
chmod +x .githooks/* scripts/*.sh scripts/checks/*.sh 2>/dev/null || true
echo "Hooks activados desde .githooks/"

