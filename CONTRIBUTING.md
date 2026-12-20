# Guía de trabajo (Alex y Julián)

## Principios
1. `main` es producción (Render despliega desde ahí). **Nadie sube directo a `main`.**
2. Todo cambio entra por Pull Request (PR) y lo revisa la otra persona.
3. Una rama = una tarea chica. Las ramas viven pocos días.
4. Los secretos nunca se suben. Si se sube uno por error, se rota la clave de inmediato.

## Reparto de carpetas (pendiente)
- `backend/`: responsable Alex. Las **migraciones** de Django las crea solo el responsable de esa etapa.
- `frontend/`: responsable Julián.
- `docs/`: cualquiera, vía PR.
- Si hay que tocar la carpeta del otro, avisar antes por chat.

## Ramas
Formato: `tipo/tema-corto`
- `feat/modelo-negocio`, `fix/middleware-subdominio`, `docs/contrato-api`, `chore/ci-tests`.

## Commits
Mensajes cortos, en presente, con el área al inicio:
- `backend: agrega modelo Negocio`
- `frontend: pantalla de login`
- `docs: actualiza wireframes`

## Rutina diaria
1. Actualizar: `git checkout main` y `git pull`.
2. Crear rama: `git checkout -b feat/tema`.
3. Trabajar y commitear seguido.
4. Subir: `git push -u origin feat/tema` y abrir el PR en GitHub.
5. La otra persona revisa, comenta y aprueba.
6. Fusionar con **Squash and merge** y borrar la rama.
7. Antes de empezar otra tarea, volver al paso 1.

## Pull Requests
- Completar la plantilla (qué cambia, cómo se probó).
- PR chicos: si pasa de ~400 líneas, dividirlo.
- No fusionar con tests fallando.

## Migraciones (Django)
- Solo una persona crea migraciones por etapa.
- Si dos ramas crean la misma migración, resolverlo con `python manage.py makemigrations --merge` antes de fusionar.
- Toda tabla nueva lleva `negocio` (tienda) salvo las globales del superadmin.

## Aislamiento entre tiendas (obligatorio)
- Toda consulta de datos de una tienda filtra por su `negocio`.
- Cada funcionalidad nueva incluye al menos un test que verifique que la tienda A no ve datos de la tienda B.

## Entorno local
- Copiar `.env.example` a `.env` y completarlo (cada uno con su propia base de desarrollo).
- No compartir claves por chat ni por email.
