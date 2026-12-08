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

