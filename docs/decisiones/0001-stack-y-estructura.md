# 0001 · Stack y estructura del proyecto

Fecha: 20/12/2026 · Estado: aprobada

## Decisiones
- **Arquitectura híbrida:** Django con plantillas para la tienda pública + API REST (DRF) y panel de dueño/superadmin en React.
- **Base de datos:** PostgreSQL en Neon. **Imágenes:** Cloudinary. **Email:** Brevo por API. **Cobros:** Mercado Pago (etapa posterior). **Tareas programadas:** cron-job.org.
- **Despliegue:** Render para backend y frontend. Vercel descartado por restricciones comerciales del plan gratuito.
- **Multi-tenant:** esquema compartido con `negocio` en cada tabla; la tienda se resuelve por subdominio.
- **Zairux no se migra:** Tienda Digital arranca de cero; Zairux seguirá en su repositorio actual hasta que se cree como una tienda más.
- **Repositorio:** monorepo privado (`backend/`, `frontend/`, `docs/`) en la cuenta personal de GitHub.
- **Cliente final:** puede comprar como invitado o crear una cuenta (opcional).
- **Piloto:** máximo 10 tiendas, alta abierta durante el MVP, infraestructura gratuita. El alta por invitación queda diferida para una etapa posterior.

## Pendiente
- Protección técnica de `main` (requiere plan de pago en repos privados): por ahora, acuerdo de equipo.
- Prueba práctica de Cloudflare con dominio `.com.ar`.
