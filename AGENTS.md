# AGENTS.md

Guía operativa para agentes que trabajen en este repositorio.

## Proyecto

SaaS multi-tenant para comercios (piloto: ropa mayorista "por curva"). Cada tienda recibe pedidos por WhatsApp.
Estado actual: **inicio del desarrollo**; `backend/` y `frontend/` son esqueletos (solo README/.gitkeep), sin dependencias ni scripts definidos todavía.

## Estructura

- `backend/` — Django + Django REST Framework: tienda pública (plantillas), API REST, tenants y suscripciones. Responsable: Alex.
- `frontend/` — React: panel del dueño y panel de superadmin; consume la API de `docs/api/`. Responsable: Julián.
- `docs/` — wireframes (`docs/wireframes/`), contrato de API (`docs/api/`) y decisiones de arquitectura (`docs/decisiones/`).
- `.github/` — plantilla de PR.

## Comandos

No hay comandos de build/lint/test configurados aún (no existen `requirements.txt`, `package.json` ni tooling).
- Backend (cuando se configure): ver `backend/README.md`.
- Frontend (cuando se configure): ver `frontend/README.md`.
- Variables de entorno: copiar `.env.example` a `.env` (nunca commitear `.env`).

## Convenciones de trabajo (ver `CONTRIBUTING.md`)

- `main` es producción; **nunca** commitear directo a `main`. Todo entra por PR.
- Ramas cortas: `tipo/tema-corto` (`feat/...`, `fix/...`, `docs/...`, `chore/...`).
- Commits en presente con área: `backend: ...`, `frontend: ...`, `docs: ...`.
- PRs chicos (~<=400 líneas), completar `.github/pull_request_template.md`, no fusionar con tests fallando. Merge: **Squash and merge**.

## Reglas críticas (no romper)

- **Aislamiento multi-tenant**: toda consulta de datos de una tienda filtra por `negocio`. Ningún dato cruza entre tiendas. Toda funcionalidad nueva debe incluir un test que verifique que la tienda A no ve datos de la tienda B.
- **Migraciones Django**: solo el responsable de la etapa crea migraciones. Conflictos se resuelven con `python manage.py makemigrations --merge` antes de fusionar. Toda tabla nueva lleva `negocio`, salvo las globales del superadmin.
- **Secretos**: nunca subir `.env`, claves ni tokens. Usar `.env.example` como referencia.
- Si hay que tocar la carpeta del otro responsable, avisar antes.

## Estilo y formato

- Respetar `.editorconfig`: UTF-8, LF, newline final, espacios (4 por defecto; 2 para `js/jsx/ts/tsx/json/css/html/yml/yaml`). No recortar trailing whitespace en `.md`.
- Mantener cambios consistentes con la estructura y patrones existentes; preferir cambios pequeños y enfocados.
