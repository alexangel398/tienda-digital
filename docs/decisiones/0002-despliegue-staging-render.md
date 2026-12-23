# 0002 · Despliegue de staging en Render

Fecha: 22/12/2026 · Estado: aprobada

## Decisiones
- **Servicio web de staging en Render (plan Free):** el directorio raíz del servicio es `backend/`.
- **Servidor WSGI:** Gunicorn (`gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`).
- **Archivos estáticos:** WhiteNoise (se ejecuta `collectstatic` en el build).
- **Configuración:** `DJANGO_SETTINGS_MODULE=config.settings.prod` y variables de entorno cargadas en Render (nunca en el repositorio).
- **Base de datos:** `DATABASE_URL` se configura como variable de entorno en Render (secreta, `sync: false` en el blueprint). Para staging se usará una base distinta de la de producción.
- **Healthcheck:** Render verifica `/health/`.
- **Despliegue automático solo con tests verdes:** Render despliega automáticamente al actualizar `main`, y `main` solo recibe cambios vía Pull Request con el check `Backend CI` en verde (ver `CONTRIBUTING.md`). No se pushea directo a `main`; si en el futuro se habilita protección de rama, se exigirá el check de CI antes del merge.

## Pendiente
- Alta del servicio en Render y carga de los valores secretos en el panel (no se guardan en el repo).
- Configurar la URL real de staging en cron-job.org cuando corresponda.
