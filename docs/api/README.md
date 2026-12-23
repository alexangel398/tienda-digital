# Contrato de la API — Tienda Digital

Contrato entre el backend (Django + DRF) y el frontend (React). Cualquier cambio de ruta, campo o comportamiento se acuerda acá antes de implementarse.

- Fuente funcional: `../Documento_Desarrollo_Tienda_Digital.md` y `../decisiones/0001-stack-y-estructura.md`.
- Catálogo completo de endpoints (borrador de referencia): `../../backend/API.md`.
- Para los módulos documentados acá (`auth` y `negocios`), este contrato es la referencia acordada.

## Convenciones generales

- **Base URL:** `/api/v1/` (el healthcheck queda fuera de la API: `GET /health/`).
- **Formato:** JSON (`Content-Type: application/json; charset=utf-8`).
- **Recursos en español y en plural** (`/productos/`, `/pedidos/`, `/negocios/`).
- **Versionado:** por prefijo (`v1`). Cambios incompatibles → nueva versión; cambios compatibles (campo opcional nuevo) se agregan a `v1`.
- **Fechas:** ISO 8601 en UTC (`2026-12-22T12:30:00Z`). El frontend convierte a hora local.
- **IDs:** enteros autoincrementales. No exponer IDs de otros tenants.
- **Listados paginados:** `?page=1&page_size=20` (máximo `page_size` = 100):

```json
{
  "count": 42,
  "next": "https://api.../api/v1/productos/?page=2",
  "previous": null,
  "results": []
}
```

## Autenticación (decisión E1)

- **Mecanismo:** token **JWT** para el panel React (dueño y superadmin), con `access` + `refresh`.
- **Header:** `Authorization: Bearer <access_token>` en endpoints autenticados.
- **Renovación:** el frontend pide un nuevo `access` con `POST /api/v1/auth/refresh/` enviando el `refresh`.
- **Logout:** se envía el `refresh` para invalidarlo (blacklist).
- **No se usa sesión con cookie** para la API del panel.
- Las rutas y ejemplos están en [`auth.md`](auth.md).

## Roles

| Rol | Descripción | Acceso |
|---|---|---|
| Público | No autenticado | Landing, registro/login, tienda pública, checkout, health |
| Dueño (`dueno`) | Autenticado, pertenece a un `negocio` | `/api/v1/onboarding/*` y panel de su negocio |
| Cliente (`cliente`) | Autenticado dentro de una tienda | `/mi-cuenta/*` de esa tienda |
| Superadmin (`superadmin`) | No atado a un negocio | `/api/v1/admin/*` |

- Endpoints autenticados sin token válido → `401`.
- Rol incorrecto o cuenta deshabilitada → `403`.
- Un dueño nunca accede a recursos de otro negocio aunque conozca el ID → `404` (no filtrar existencia).
- El `negocio` del panel se obtiene del usuario autenticado (`request.user.negocio`); nunca se confía en un `negocio_id` enviado por el cliente.

## Formato uniforme de errores

```json
{
  "error": {
    "code": "validation_error",
    "message": "Los datos enviados no son válidos.",
    "details": {
      "email": ["Este email ya está registrado."],
      "subdominio": ["Subdominio no disponible."]
    }
  }
}
```

| Código HTTP | Uso |
|---|---|
| 400 | Validación / regla de negocio |
| 401 | No autenticado / token inválido o vencido |
| 403 | Sin permiso / cuenta no verificada / tienda suspendida / prueba vencida |
| 404 | No existe o no pertenece al tenant |
| 409 | Conflicto de estado |
| 500 | Error interno (no exponer detalle sensible) |

## Documentos

- [`auth.md`](auth.md) — registro, login, refresh, logout, verificación de email y recuperación de contraseña.
- [`negocios.md`](negocios.md) — onboarding del negocio (creación, subdominio, plantilla, publicación y estado).
