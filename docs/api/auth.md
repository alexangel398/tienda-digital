# API · Autenticación (dueño / superadmin)

Autenticación por **JWT**: el login devuelve `access` y `refresh`. El `access` se envía en el header `Authorization: Bearer <access_token>`.

## Rutas

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| POST | `/api/v1/auth/registro/` | pública | Crea la cuenta de dueño (no crea la tienda aún). |
| POST | `/api/v1/auth/login/` | pública | Login y emisión de tokens JWT. |
| POST | `/api/v1/auth/refresh/` | pública (refresh) | Renueva el `access` token. |
| POST | `/api/v1/auth/logout/` | autenticada | Invalida el `refresh` token (blacklist). |
| GET | `/api/v1/auth/yo/` | autenticada | Datos del usuario actual y su negocio/rol. |
| POST | `/api/v1/auth/verificar-email/` | pública | Confirma el email con un token. |
| POST | `/api/v1/auth/reenviar-verificacion/` | autenticada (dueño) | Reenvía el email de verificación. |
| POST | `/api/v1/auth/recuperar-password/` | pública | Envía email de recuperación de contraseña. |
| POST | `/api/v1/auth/restablecer-password/` | pública | Restablece la contraseña con un token. |

## POST `/api/v1/auth/registro/`

Request:

```json
{
  "nombre": "Juan",
  "email": "juan@email.com",
  "password": "********"
}
```

Response `201`:

```json
{
  "id": 10,
  "nombre": "Juan",
  "email": "juan@email.com",
  "rol": "dueno",
  "email_verificado": false
}
```

Errores: `400` email ya registrado / contraseña débil / datos inválidos.

## POST `/api/v1/auth/login/`

Request:

```json
{
  "email": "juan@email.com",
  "password": "********"
}
```

Response `200`:

```json
{
  "access": "<jwt>",
  "refresh": "<jwt>",
  "usuario": {
    "id": 10,
    "nombre": "Juan",
    "email": "juan@email.com",
    "rol": "dueno",
    "negocio_id": 1
  }
}
```

Notas:
- Si el usuario todavía no creó su negocio, `negocio_id` es `null`.
- Errores: `401` credenciales inválidas; `403` cuenta deshabilitada.

## POST `/api/v1/auth/refresh/`

Request:

```json
{
  "refresh": "<jwt>"
}
```

Response `200`:

```json
{
  "access": "<jwt>"
}
```

Errores: `401` refresh inválido, vencido o en blacklist.

## POST `/api/v1/auth/logout/`

Requiere `Authorization: Bearer <access_token>`.

Request:

```json
{
  "refresh": "<jwt>"
}
```

Response `204 No Content` (sin body). El `refresh` queda invalidado (blacklist).

Errores: `401` no autenticado / token inválido.

## GET `/api/v1/auth/yo/`

Requiere `Authorization: Bearer <access_token>`.

Response `200` (usuario con negocio):

```json
{
  "id": 10,
  "nombre": "Juan",
  "email": "juan@email.com",
  "rol": "dueno",
  "email_verificado": true,
  "negocio": {
    "id": 1,
    "nombre": "Zairux Indumentaria",
    "subdominio": "zairux",
    "estado": "borrador"
  }
}
```

Si el usuario todavía no tiene negocio, `negocio` es `null`.

Errores: `401` no autenticado / token inválido.

## POST `/api/v1/auth/verificar-email/`

Request:

```json
{
  "token": "<token-de-verificacion>"
}
```

Response `200`:

```json
{
  "email": "juan@email.com",
  "email_verificado": true
}
```

Errores: `400` token inválido o vencido.

## POST `/api/v1/auth/reenviar-verificacion/`

Requiere `Authorization: Bearer <access_token>` (dueño).

Request: sin body.

Response `200`:

```json
{
  "detail": "Se reenvió el email de verificación."
}
```

Errores: `401` no autenticado; `400` el email ya está verificado.

## POST `/api/v1/auth/recuperar-password/`

Request:

```json
{
  "email": "juan@email.com"
}
```

Response `200` (siempre el mismo mensaje, exista o no el email):

```json
{
  "detail": "Si el email está registrado, se envió un enlace de recuperación."
}
```

Errores: `400` datos inválidos.

## POST `/api/v1/auth/restablecer-password/`

Request:

```json
{
  "token": "<token-de-recuperacion>",
  "password": "<nueva-password>"
}
```

Response `200`:

```json
{
  "detail": "Contraseña actualizada."
}
```

Errores: `400` token inválido o vencido / contraseña débil.
