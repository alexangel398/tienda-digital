# AGENTS.md (frontend)

Guía operativa para agentes que trabajen en `frontend/`. Complementa al `AGENTS.md` de la raíz.

## Alcance

- SPA en React para el **panel del dueño** (y base futura del panel de superadmin).
- Consume la API REST del backend (`/api/v1/`, contrato en `../docs/api/`).
- La **tienda pública** NO va acá: se sirve con plantillas Django desde `backend/` (ver `../docs/Documento_Desarrollo_Tienda_Digital.md`).

## Stack

- React 19 + Vite 8 (ESM, JSX).
- Tailwind CSS v4 vía `@tailwindcss/vite` (configurada en `vite.config.js`; estilos base/tokens en `src/index.css`).
- React Router DOM para rutas.
- Lint: `oxlint` (`npm run lint`).

## Comandos

Ejecutar desde `frontend/`:

```bash
npm install
npm run dev      # http://localhost:5173
npm run build    # build de producción en dist/
npm run preview  # previsualiza dist/
npm run lint
```

No hay tests configurados todavía.

## Variables de entorno

- `VITE_API_URL` — URL base de la API. Definirla en el `.env` de la raíz (ver `../.env.example`); valor por defecto de referencia: `http://localhost:8000/api`.
- Solo variables con prefijo `VITE_` se exponen al cliente. No hardcodear secretos ni tokens.

## Estructura

- `src/main.jsx` — entrada; monta `BrowserRouter`.
- `src/App.jsx` — definición de rutas.
- `src/layouts/` — layouts compartidos (`AuthLayout`, `PanelLayout`).
- `src/pages/` — páginas de autenticación (`LoginPage`, `RegisterPage`).
- `src/pages/panel/` — vistas del panel del dueño (Inicio, Productos, Pedidos, Clientes, Diseño, Mi plan).
- `src/lib/` — utilidades/clientes (API, auth); crear según se necesite.
- `public/` — assets estáticos.

## Rutas actuales (MVP dueño)

- Auth: `/login`, `/registro`.
- Panel: `/panel`, `/panel/productos`, `/panel/pedidos`, `/panel/clientes`, `/panel/diseno`, `/panel/plan`.
- `/` redirige a `/login`.

Al agregar vistas, respetar el inventario de `../docs/Documento_Desarrollo_Tienda_Digital.md` (ej. detalle `/panel/productos/:id`, `/panel/pedidos/:id`) y el contrato de `../docs/api/`.

## Convenciones

- UI en español (textos, labels, mensajes).
- Estilos con utilidades Tailwind; mantener consistencia visual con las pantallas existentes. Tokens/tema en `src/index.css` (`@theme`).
- Componentes funcionales con hooks; nombres en PascalCase para componentes, camelCase para funciones/variables.
- Mantener el panel como SPA cliente; no mezclar lógica de la tienda pública Django.
- Cambios pequeños y enfocados; no agregar dependencias sin necesidad.

## Integración con backend (pendiente)

- La autenticación será JWT (`POST /api/v1/auth/login/`) y las llamadas deberán enviar `Authorization: Bearer <token>`.
- Manejar estados de carga, vacío y error en vistas que consuman la API.
- Respetar aislamiento multi-tenant: el frontend solo opera sobre los datos que la API devuelve para el tenant autenticado; no asumir IDs ni datos de otra tienda.
- No inventar endpoints: seguir `../docs/api/` y coordinar cambios de contrato con backend.

## Reglas del repo

- No commitear directo a `main`; trabajar en rama `tipo/tema-corto` y abrir PR (ver `../CONTRIBUTING.md`).
- No subir `.env` ni secretos.
- Si hay que tocar `backend/` o `docs/` fuera de lo necesario, coordinar.