"""
Django base settings for Tienda Digital.

Reads configuration from environment variables (see repo-root .env.example).
No secrets are hardcoded in this file.
"""

from pathlib import Path
import os

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

# backend/
BASE_DIR = Path(__file__).resolve().parent.parent.parent
# Load repo-root .env (CWD .env also works if already loaded by the platform).
load_dotenv(BASE_DIR.parent / ".env")


def env(name: str, default: str | None = None, required: bool = False) -> str | None:
    value = os.getenv(name, default)
    if required and (value is None or value == ""):
        raise ImproperlyConfigured(f"Missing required environment variable: {name}")
    return value


def env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_list(name: str, default: list[str] | None = None) -> list[str]:
    value = os.getenv(name)
    if value is None:
        return default or []
    return [item.strip() for item in value.split(",") if item.strip()]


SECRET_KEY = env("DJANGO_SECRET_KEY", required=True)

DEBUG = env_bool("DJANGO_DEBUG", default=False)

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", default=[])

# Base domain used to resolve tenant stores by subdomain.
BASE_DOMAIN = env("BASE_DOMAIN", default="localhost")

# Máximo de tiendas del piloto (luego pasa a la configuración global, G18).
PILOTO_MAX_TIENDAS = int(env("PILOTO_MAX_TIENDAS", default="10"))

# Días de prueba gratuita de cada tienda nueva (luego pasa a la configuración global, G18).
DIAS_PRUEBA_DEFAULT = int(env("DIAS_PRUEBA_DEFAULT", default="20"))

# Registro abierto por defecto. Si hay abuso, se activa y vuelve el código de invitación.
REGISTRO_REQUIERE_INVITACION = env_bool("REGISTRO_REQUIERE_INVITACION", default=False)

# Documentación interactiva de la API (/api/docs/). Activa en desarrollo; en producción, apagada.
API_DOCS_ACTIVAS = env_bool("API_DOCS_ACTIVAS", default=DEBUG)

# Proxies delante de la app (en Render: 1) para identificar bien la IP en los límites de uso.
NUM_PROXIES = int(env("NUM_PROXIES", default="0"))

# Email: en desarrollo salen por consola; en producción se conecta Brevo.
EMAIL_BACKEND = env("EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend")
DEFAULT_FROM_EMAIL = env(
    "DEFAULT_FROM_EMAIL", default="Tienda Digital <no-responder@tiendadigital.com.ar>"
)
# URL del panel React, para armar los enlaces de los mails.
FRONTEND_URL = env("FRONTEND_URL", default="http://localhost:5173")

# Enlace de recuperar contraseña: vale 1 hora y se usa una sola vez.
PASSWORD_RESET_TIMEOUT = 3600

# Bloqueo temporal del login tras intentos fallidos (por email y por IP).
LOGIN_MAX_INTENTOS = 5
LOGIN_BLOQUEO_SEGUNDOS = 15 * 60

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "drf_spectacular",
    "nucleo",
    "cuentas",
    "onboarding",
    "negocio",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "nucleo.middleware.TenantMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
AUTH_USER_MODEL = "cuentas.Usuario"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DATABASE_URL = env("DATABASE_URL", required=True)
DATABASES = {
    "default": dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=600,
        ssl_require=False,
    )
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "es-ar"
TIME_ZONE = "America/Argentina/Buenos_Aires"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    # API cerrada por defecto: cada vista pública debe declarar AllowAny.
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "config.errores.manejador_de_errores",
    "DEFAULT_THROTTLE_RATES": {
        "registro": "10/hour",
        "reenviar_verificacion": "1/min",
        "recuperar_password": "1/min",
    },
    "NUM_PROXIES": NUM_PROXIES,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "Tienda Digital API",
    "DESCRIPTION": "API del panel del dueño y del superadmin.",
    "VERSION": "1.1.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "SWAGGER_UI_SETTINGS": {"persistAuthorization": True},
}

from datetime import timedelta  # noqa: E402

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": True,
    "UPDATE_LAST_LOGIN": True,
}
