# API · Negocios y onboarding

Endpoints del **onboarding del dueño autenticado** para crear y configurar su negocio (tenant). Todas las rutas requieren `Authorization: Bearer <access_token>` con rol `dueno`.

El `negocio` se obtiene siempre del usuario autenticado (`request.user.negocio`). El dueño solo puede operar sobre su propio negocio.

Estados del negocio: `borrador`, `publicada`, `suspendida`, `dada_de_baja`. (El estado de la suscripción/prueba es independiente y se consulta en `/api/v1/mi-plan/`.)

## Rutas

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| POST | `/api/v1/onboarding/negocio/` | dueño | Crea el negocio (tenant) y lo asocia al usuario. |
| GET | `/api/v1/onboarding/subdominio-disponible/` | dueño | Valida disponibilidad de un subdominio. |
| PATCH | `/api/v1/onboarding/plantilla/` | dueño | Guarda la plantilla elegida. |
| POST | `/api/v1/onboarding/publicar/` | dueño | Publica la tienda (requiere email verificado y datos mínimos). |
| GET | `/api/v1/onboarding/estado/` | dueño | Estado actual del onboarding (para reanudar). |

## GET `/api/v1/onboarding/subdominio-disponible/?subdominio=zairux`

Query params:
- `subdominio` (obligatorio): minúsculas, números y guiones; longitud y lista de reservados (`www`, `api`, `admin`, `mail`, etc.).

Response `200`:

```json
{
  "subdominio": "zairux",
  "disponible": true
}
```

Notas:
- Si el subdominio está ocupado o reservado, responde `200` con `"disponible": false`.
- Formato inválido o falta el parámetro → `400`.

## POST `/api/v1/onboarding/negocio/`

Request:

```json
{
  "nombre": "Zairux Indumentaria",
  "subdominio": "zairux",
  "whatsapp": "+5491112345678",
  "rubro": "indumentaria"
}
```

Response `201`:

```json
{
  "id": 1,
  "nombre": "Zairux Indumentaria",
  "subdominio": "zairux",
  "estado": "borrador",
  "fecha_vencimiento_prueba": "2026-11-20T00:00:00Z"
}
```

Errores:
- `400` subdominio ocupado o inválido / datos inválidos.
- `409` el usuario ya tiene un negocio.

## PATCH `/api/v1/onboarding/plantilla/`

Request:

```json
{
  "plantilla": "minimal"
}
```

Response `200`:

```json
{
  "id": 1,
  "plantilla": "minimal"
}
```

Errores:
- `400` plantilla inválida.
- `409` el usuario todavía no creó su negocio.

## POST `/api/v1/onboarding/publicar/`

Request: sin body.

Response `200`:

```json
{
  "id": 1,
  "estado": "publicada",
  "publicado": true
}
```

Requisitos y errores:
- El email debe estar verificado; si no, `403` con `code: "email_no_verificado"` y el negocio permanece en `borrador`.
- Requiere negocio con datos mínimos.
- Si ya está publicada, `409` (conflicto de estado).

## GET `/api/v1/onboarding/estado/`

Response `200` (dueño con negocio):

```json
{
  "email_verificado": true,
  "tiene_negocio": true,
  "onboarding_completo": false,
  "negocio": {
    "id": 1,
    "nombre": "Zairux Indumentaria",
    "subdominio": "zairux",
    "estado": "borrador",
    "plantilla": "minimal"
  }
}
```

Si el dueño todavía no creó el negocio, `tiene_negocio` es `false` y `negocio` es `null`.

Errores: `401` no autenticado / token inválido.

## Notas de multi-tenant

- Toda consulta filtra por el `negocio` del usuario autenticado.
- No se acepta `negocio_id` enviado por el cliente para operar sobre datos del dueño.
- Acceder a un recurso de otro negocio responde `404`.
- Los endpoints de superadmin sobre negocios (`/api/v1/admin/negocios/...`) quedan fuera de este contrato (se documentarán en su tarjeta).
