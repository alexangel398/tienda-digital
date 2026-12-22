# Backend (Django)

API REST (Django + Django REST Framework) y base del backend de Tienda Digital.

## Requisitos

- Python 3.12+ (probado con Python 3.14)
- PostgreSQL local (para desarrollo) / Neon (producción, más adelante)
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

## Configuración de desarrollo vs producción

- Desarrollo (por defecto): `config.settings.dev`
- Producción: `config.settings.prod`

Podés cambiar el módulo de settings con la variable de entorno
`DJANGO_SETTINGS_MODULE`.

```powershell
$env:DJANGO_SETTINGS_MODULE = "config.settings.prod"
.\.venv\Scripts\python.exe manage.py check
```

En producción, `DJANGO_ALLOWED_HOSTS` es obligatorio y la configuración activa
cookies seguras/HTTPS.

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
