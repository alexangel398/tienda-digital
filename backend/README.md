# Backend (Django)

API REST (Django + Django REST Framework) y base del backend de Tienda Digital.

## Requisitos

- Python 3.12+ (probado con Python 3.14)
- PostgreSQL local o Neon (desarrollo) / Neon (producción, más adelante)
- Git

## Estructura

```text
backend/
  config/           # Proyecto Django (settings, urls, asgi/wsgi)
    settings/
      base.py       # Configuración común (lee variables de entorno)
      dev.py        # Configuración de desarrollo
      prod.py       # Configuración de producción
  manage.py
  requirements.txt
  .venv/            # Entorno virtual local (no se commitea)
```

## Configuración por entorno

Los settings leen variables desde el archivo `.env` en la **raíz del repositorio**
(ver `../.env.example`). No hay secretos hardcodeados en el código.

Variables mínimas para levantar el backend local:

- `DJANGO_SECRET_KEY`: clave secreta de Django (valor local cualquiera, no compartir).
- `DJANGO_DEBUG`: `True` en desarrollo.
- `DJANGO_ALLOWED_HOSTS`: hosts permitidos, separados por coma.
- `DATABASE_URL`: URL de PostgreSQL.

Ejemplo de `.env` local (no commitear):

```env
DJANGO_SECRET_KEY=django-insecure-cambiar-en-local
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,.localhost
BASE_DOMAIN=localhost
DATABASE_URL=postgres://postgres:postgres@localhost:5432/tienda_digital
```

> La base de datos `tienda_digital` debe existir previamente en tu PostgreSQL local.

## Levantar en desarrollo (Windows / PowerShell)

Desde la raíz del repo:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Crear tu `.env` local (si todavía no existe):

```powershell
Copy-Item ..\.env.example ..\.env
# Luego editar ..\.env con tus valores locales
```

Aplicar migraciones y levantar el servidor:

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

El backend queda disponible en:

- Healthcheck (para cron-job.org): http://127.0.0.1:8000/health/
- Alias: http://127.0.0.1:8000/api/health/
- Admin Django: http://127.0.0.1:8000/admin/

## Base de datos de desarrollo en Neon

Decisión vigente: `../docs/decisiones/0003-base-datos-desarrollo-neon.md`.

1. En el proyecto de Neon, crear (o usar) una rama de desarrollo propia, por ejemplo `dev-alex`, separada de `main` (producción) y `staging`. Nunca usar la rama de producción para desarrollo.
2. En Neon, copiar la connection string **directa** de esa rama (el host NO lleva `-pooler`) y pegarla en el `.env` de la raíz como `DATABASE_URL`. Debe incluir `sslmode=require`:

   ```env
   DATABASE_URL=postgresql://usuario:password@ep-xxxx.us-east-2.aws.neon.tech/neondb?sslmode=require
   ```

3. Aplicar migraciones y verificar:

   ```powershell
   cd backend
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py check
   ```

Notas:
- Para la app desplegada en Render se usa la connection string **pooled** (host con `-pooler`), porque maneja mejor las conexiones concurrentes.
- No commitear `.env` ni pegar la URL en el repo/chat: contiene la contraseña.
- El workflow de CI (`.github/workflows/backend-ci.yml`) usa su propio PostgreSQL 16 de servicio y no se conecta a Neon.
- Si `migrate` falla, revisar que la rama de Neon esté activa, que la URL sea la directa y que la base tenga `sslmode=require`.

## Configuración de desarrollo vs producción

- Desarrollo (por defecto): `config.settings.dev`
- Producción: `config.settings.prod`

Podés cambiar el módulo de settings con la variable de entorno
`DJANGO_SETTINGS_MODULE`.

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.prod"
.\.venv\Scripts\python.exe manage.py check
```

En producción, `DJANGO_ALLOWED_HOSTS` debe estar definido (o Render aporta
`RENDER_EXTERNAL_HOSTNAME`, que se agrega automáticamente) y la configuración activa
cookies seguras/HTTPS.

## Despliegue en Render (staging)

El repo incluye `../render.yaml` (Blueprint) con la configuración del servicio de staging:

- **Root Directory:** `backend/`
- **Runtime:** Python 3.14.3
- **Build Command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- **Start Command:** `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`
- **Health Check Path:** `/health/`
- **Auto-Deploy:** activado desde `main` (solo se mergean PRs con `Backend CI` en verde; ver `../docs/decisiones/0002-despliegue-staging-render.md`).

Variables de entorno a cargar en Render (panel > Environment; nunca en el repo):

- `DJANGO_SETTINGS_MODULE=config.settings.prod`
- `DJANGO_DEBUG=False`
- `DJANGO_SECRET_KEY` (en el Blueprint se genera automáticamente)
- `DATABASE_URL` (URL de PostgreSQL de staging; secreta)
- `DJANGO_ALLOWED_HOSTS` (opcional: Render agrega `RENDER_EXTERNAL_HOSTNAME`; usar si hay dominios extra)
- `CSRF_TRUSTED_ORIGINS` (opcional; Render agrega el origen `https://<host>`)

Pasos rápidos:

1. En Render: **New > Blueprint** y elegir este repositorio (o crear un Web Service manual con los datos de arriba).
2. Completar `DATABASE_URL` con la base de staging (distinta de producción).
3. Esperar el deploy y verificar que `https://<servicio>.onrender.com/health/` responda `{"status":"ok"}`.
4. Cuando la base real esté conectada, aplicar migraciones (`python manage.py migrate`) desde una terminal local apuntando a esa base o desde la Shell de Render.

## Tests

```powershell
cd backend
.\.venv\Scripts\python.exe manage.py test
```

## Verificación rápida

```powershell
cd backend
.\.venv\Scripts\python.exe manage.py check
```

## Notas

- No subir `.env` ni secretos al repositorio.
- La base de datos local es PostgreSQL; más adelante se configurará Neon.
- DRF está instalado como base para la API (`/api/`).
