# Tienda Digital

Plataforma SaaS multi-tenant para que comercios (empezando por ropa mayorista "por curva") armen su tienda online y reciban los pedidos por WhatsApp.

> Estado: inicio del desarrollo. Piloto limitado a 10 tiendas con infraestructura gratuita.

## Estructura del repositorio

| Carpeta | Contenido |
|---|---|
| `backend/` | Django: tienda pública (plantillas), API REST (DRF), tenants, suscripciones |
| `frontend/` | React: panel del dueño y panel de superadmin |
| `docs/` | Wireframes, contrato de API y decisiones de arquitectura |
| `.github/` | Plantilla de Pull Request y (más adelante) flujos de CI |

## Stack

Django + Django REST Framework · React · PostgreSQL (Neon) · Cloudinary (imágenes) · Brevo (email transaccional) · Mercado Pago (cobros, etapa posterior) · cron-job.org (tareas programadas) · Render (despliegue).

## Cómo arrancar

1. Clonar el repo y copiar `.env.example` a `.env` (cada carpeta indica qué variables usa).
2. Backend: ver `backend/README.md`.
3. Frontend: ver `frontend/README.md`.
4. Antes de tocar nada, leer `CONTRIBUTING.md`.

## Reglas de oro

- Nunca subir secretos (`.env`, claves, tokens).
- Nunca subir directo a `main`: todo entra por Pull Request.
- Cada consulta a la base filtra por tienda (`negocio`): ningún dato cruza entre tiendas.
