# 0001 — Licencia Apache-2.0 con archivo NOTICE de atribución

- **Fecha:** 2026-12-08
- **Estado:** aceptada

## Contexto

AgentFit es un proyecto open source que busca adopción amplia, pero el autor requiere que
cualquier uso, redistribución u obra derivada conserve una mención explícita al repositorio
original (`https://github.com/FernanApps/AgentFit`) como creador inicial.

## Decisión

Adoptar la licencia **Apache-2.0** (`LICENSE` oficial sin modificar) acompañada de un archivo
`NOTICE` que identifica a `FernanApps` y al repositorio original, e incluir ambos archivos en
`license-files` dentro de `pyproject.toml` para que viajen en los paquetes distribuidos.

## Alternativas descartadas

- **MIT:** solo obliga a conservar el aviso de copyright y el texto de la licencia, pero no tiene un mecanismo estructurado de atribución visible como el archivo `NOTICE` de la sección 4(d) de Apache-2.0.
- **GPL / AGPL:** impone copyleft fuerte y reduce adopción en equipos y empresas, contradiciendo el principio de licencia permisiva de `PLAN.md`.

## Consecuencias

- Se gana compatibilidad empresarial, protección de patentes y obligación legal de conservar `NOTICE` en redistribuciones y derivados (Apache-2.0, sección 4(d)).
- Hay que vigilar que `LICENSE` y `NOTICE` se incluyan siempre en los artefactos de `uv build` (verificado en B9).
