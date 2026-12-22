# Frontend (React + Vite)

Panel web para **dueños de tiendas** (y base para el panel de superadmin). Consume la API REST del backend (`/api/v1/`).

## Requisitos

- Node.js 20+ (probado con Node 24)
- npm

## Instalación y uso

```bash
cd frontend
npm install
npm run dev      # servidor de desarrollo (http://localhost:5173)
npm run build    # build de producción en dist/
npm run preview  # previsualiza el build
npm run lint     # oxlint
```

## Variables de entorno

Copiar `.env.example` (en la raíz del repo) a `.env` y definir:

- `VITE_API_URL` — URL base de la API (por defecto `http://localhost:8000/api`).

Vite solo expone al cliente variables con prefijo `VITE_`.

## Estructura

- `src/layouts/` — layouts de autenticación y panel.
- `src/pages/` — páginas de login/registro.
- `src/pages/panel/` — vistas del panel del dueño (inicio, productos, pedidos, clientes, diseño, plan).
- `src/lib/` — utilidades (cliente API, auth), a completar en la etapa de integración.

## Estado

Esqueleto inicial (navegación y vistas de ejemplo). La conexión con la API se implementa cuando el backend exponga los endpoints de `docs/api/`.
