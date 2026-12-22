# Backend (Django): reglas específicas

- Este archivo se suma al `AGENTS.md` de la raíz.
- Toda configuración sale de variables de entorno (ver `../.env.example`). Nada de claves en el código.
- Modelos de una tienda: heredan de una base que incluye `negocio` y un manager que filtra por la tienda actual (se crea en la etapa 2).
- Cada vista, serializer y comando de administración se prueba con **dos tiendas** para verificar que no hay fuga de datos.
- Las migraciones las crea una sola persona por etapa. Si hay choque: `python manage.py makemigrations --merge`.
- La tienda se identifica por el subdominio (`BASE_DOMAIN`; en desarrollo `zairux.localhost`).
- La tarea diaria de vencimientos debe ser idempotente y protegida por `CRON_SECRET_TOKEN`.
- Estados de cuenta (Borrador, Publicada, Suspendida, Dada de baja) y de suscripción (Prueba, Activa, Vencida, Gracia, Cancelada) son independientes. Al vencer una prueba nunca se borran datos.
- Antes de agregar una dependencia, preguntá: confirmá compatibilidad con Python 3.14.
