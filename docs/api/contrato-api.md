# API — Tienda Digital: contrato y mapa de integración

Documento de referencia para el desarrollo de la API REST del proyecto. Define convenciones, autenticación, reglas multi-tenant y el catálogo de endpoints del MVP.

> Fuente funcional: `../Documento_Desarrollo_Tienda_Digital.md` y `../decisiones/0001-stack-y-estructura.md`.  
> Este documento es el contrato entre backend y frontend; cualquier cambio de ruta, campo o comportamiento se acuerda acá antes de implementarse.

Este es el documento único para el contrato de API y el estado de conexión entre frontend y backend. El contrato describe el comportamiento acordado; el mapa de abajo distingue lo que el código local ya implementa de lo que todavía está planificado.

## 1. Principios generales

- **Base URL:** `/api/v1/`
- **Formato:** JSON (`Content-Type: application/json; charset=utf-8`) salvo endpoints de webhook que deban aceptar el formato del proveedor.
- **Estilo:** REST orientado a recursos. Nombres de recursos en español y en plural, coherentes con el dominio (`/productos/`, `/pedidos/`, `/negocios/`).
- **Versionado:** por prefijo de ruta (`v1`). Cambios incompatibles → nueva versión; cambios compatibles (campo nuevo opcional) se agregan en `v1`.
- **Fechas:** ISO 8601 en UTC (`2026-10-15T12:30:00Z`). El frontend convierte a hora local para mostrar.
- **Montos:** números decimales en string o decimal JSON con 2 decimales según se defina en implementación; nunca float. (Definir en el primer modelo y mantener consistente).
- **IDs:** enteros autoincrementales (PK). No exponer IDs de otros tenants por listados públicos.

## 2. Multi-tenant (regla crítica)

- Toda tabla operativa tiene `negocio` (FK al tenant). **Toda consulta filtra por `negocio`**. Ningún dato cruza entre tiendas.
- La tienda/negocio se resuelve así:
  - **Tienda pública / endpoints públicos de tienda:** por subdominio tomado del header `Host` (ej. `zairux.tiendadigital.com.ar`). El middleware/servicio de tenant inyecta el `negocio` activo en el request.
  - **Panel del dueño / API autenticada de dueño:** el `negocio` se obtiene del usuario autenticado (`request.user.negocio`). **Nunca** confiar en un `negocio_id` enviado por el cliente para datos del dueño.
  - **Superadmin:** no está atado a un negocio; opera sobre el recurso `negocios` de forma global.
- Toda funcionalidad nueva incluye un test que verifique que la tienda A no ve/modifica datos de la tienda B.
- Tablas globales (sin `negocio`): `Plan`, configuración global de plataforma, superadmin (según modelo de usuario elegido).

## 3. Autenticación y permisos

- **Mecanismo:** JWT (access + refresh) para el panel React (dueño y superadmin).
- **Header:** `Authorization: Bearer <access_token>`.
- **Roles:**
  - `visitante`: no autenticado.
  - `dueno`: autenticado, pertenece a un `negocio`. Acceso solo a recursos de su negocio.
  - `cliente`: autenticado en el contexto de una tienda (cuenta opcional). Acceso solo a sus propios pedidos/datos dentro de esa tienda.
  - `superadmin`: autenticado, acceso global a endpoints `/admin/*`.

| Rol | Puede acceder a |
|---|---|
| Público | landing/registro/login, tienda pública, checkout, webhooks/health (según caso) |
| Dueño | `/panel/*` (sus productos, pedidos, clientes, diseño, plan) |
| Cliente | `/mi-cuenta/*` de la tienda donde se registró |
| Superadmin | `/admin/*` |

**Reglas:**
- Endpoints de panel devuelven `401` si no hay token válido, `403` si el rol no corresponde.
- Un dueño no puede acceder a recursos de otro negocio aunque conozca el ID (responder `404` para no filtrar existencia).
- El token de `cliente` es válido solo para el `negocio` donde se emitió.

## 4. Convenciones de respuesta

### 4.1 Éxito

- `200 OK`: lectura/actualización exitosa.
- `201 Created`: recurso creado (incluir el recurso en el body).
- `204 No Content`: eliminación exitosa (o acción sin cuerpo).

Ejemplo:
```json
{
  "id": 1,
  "nombre": "Remera básica",
  "precio": "5000.00",
  "activo": true
}
```

### 4.2 Listados paginados

Parámetros: `?page=1&page_size=20` (máximo `page_size` = 100).

```json
{
  "count": 42,
  "next": "https://api.../api/v1/productos/?page=2",
  "previous": null,
  "results": [ ... ]
}
```

### 4.3 Errores

Formato uniforme:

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

Códigos HTTP esperados:

| Código | Uso |
|---|---|
| 400 | Validación / regla de negocio |
| 401 | No autenticado / token inválido o vencido |
| 403 | Sin permiso / cuenta no verificada / tienda suspendida / prueba vencida |
| 404 | No existe (o no pertenece al tenant) |
| 409 | Conflicto de estado (ej. pedido ya borrado, webhook ya procesado cuando aplique) |
| 413 | Archivo demasiado grande |
| 429 | Límite de uso excedido (ej. cuota de imágenes) |
| 500 | Error interno (no exponer detalle sensible) |

## 5. Catálogo de endpoints

### 5.1 Salud y operativos

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/health/` | pública | Healthcheck para Render/cron-job. Responde `200 {"status":"ok"}`. No toca lógica de negocio pesada. |
| POST | `/api/v1/cron/check-trials/` | token de cron (header `X-Cron-Token`) | Revisa vencimientos de prueba, envía mails de aviso/vencimiento y suspende tiendas vencidas. Idempotente por día/negocio. |

**POST /api/v1/cron/check-trials/** (interno)
- Auth: `X-Cron-Token` configurado por env; rechazar si falta o no coincide (`401`).
- Respuesta 200:
```json
{
  "procesados": 10,
  "avisos_enviados": 2,
  "vencidos": 1
}
```

---

### 5.2 Autenticación (dueño/superadmin)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| POST | `/api/v1/auth/registro/` | pública | Crea cuenta de dueño (no crea la tienda aún). |
| POST | `/api/v1/auth/login/` | pública | Login y emisión de JWT. |
| POST | `/api/v1/auth/refresh/` | pública (refresh token) | Renueva access token. |
| POST | `/api/v1/auth/logout/` | autenticada | Invalida refresh token (blacklist) si se usa blacklist. |
| GET | `/api/v1/auth/yo/` | autenticada | Datos del usuario actual y su negocio/rol. |
| POST | `/api/v1/auth/verificar-email/` | pública | Confirma email con token. |
| POST | `/api/v1/auth/reenviar-verificacion/` | autenticada (dueño) | Reenvía mail de verificación. |
| POST | `/api/v1/auth/recuperar-password/` | pública | Envía mail de recuperación. |
| POST | `/api/v1/auth/restablecer-password/` | pública | Restablece contraseña con token. |
| POST | `/api/v1/auth/cambiar-password/` | autenticada (dueño) | Cambia la contraseña conociendo la actual. |

**POST /api/v1/auth/registro/**
```json
// Request
{
  "nombre": "Juan",
  "email": "juan@email.com",
  "password": "********",
  "acepta_terminos": true
}

// Response 201
{
  "id": 10,
  "nombre": "Juan",
  "email": "juan@email.com",
  "rol": "dueno",
  "email_verificado": false
}
```
Errores: `400` email ya registrado / password débil.

Durante el MVP, el registro es abierto y no envía código de invitación. La invitación queda diferida; el backend conserva el mecanismo opcional para una etapa futura y debe mantenerse `REGISTRO_REQUIERE_INVITACION=False`.

**POST /api/v1/auth/login/**
```json
// Request
{ "email": "juan@email.com", "password": "********" }

// Response 200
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
Errores: `401` credenciales inválidas. `403` cuenta deshabilitada.

**GET /api/v1/auth/yo/**
```json
// Response 200
{
  "id": 10,
  "nombre": "Juan",
  "email": "juan@email.com",
  "rol": "dueno",
  "email_verificado": true,
  "negocio": { "id": 1, "nombre": "Zairux", "subdominio": "zairux", "estado": "en_prueba" }
}
```

---

### 5.3 Onboarding (dueño autenticado)

El onboarding se completa en pasos; cada paso persiste datos. El dueño debe estar autenticado.

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| POST | `/api/v1/onboarding/negocio/` | dueño | Crea el negocio (tenant) y lo asocia al usuario. |
| GET | `/api/v1/onboarding/subdominio-disponible/` | dueño | Valida disponibilidad de subdominio. |
| PATCH | `/api/v1/onboarding/plantilla/` | dueño | Guarda la plantilla elegida. |
| POST | `/api/v1/onboarding/publicar/` | dueño | Publica la tienda (requiere email verificado y datos mínimos). |
| GET | `/api/v1/onboarding/estado/` | dueño | Estado actual del onboarding (para reanudar). |

**GET /api/v1/onboarding/subdominio-disponible/?subdominio=zairux**
```json
// Response 200
{ "subdominio": "zairux", "disponible": true }
```
Validaciones: formato (minúsculas, números, guiones), longitud, lista de reservados (`www`, `api`, `admin`, `mail`, etc.).

**POST /api/v1/onboarding/negocio/**
```json
// Request
{
  "nombre": "Zairux Indumentaria",
  "subdominio": "zairux",
  "whatsapp": "+5491112345678",
  "rubro": "indumentaria"
}

// Response 201
{
  "id": 1,
  "nombre": "Zairux Indumentaria",
  "subdominio": "zairux",
  "estado": "borrador",
  "fecha_vencimiento_prueba": "2026-11-20T00:00:00Z"
}
```
Errores: `400` subdominio ocupado/inválido. `409` el usuario ya tiene negocio.

**POST /api/v1/onboarding/publicar/**
- Requisitos: email verificado, negocio con datos mínimos, al menos 1 producto (o permitir publicar sin producto, según decisión; por defecto: permitir, pero avisar).
- Si email no verificado: `403` con `code: "email_no_verificado"` y la tienda queda/permanece en `borrador`.
- Respuesta 200:
```json
{ "id": 1, "estado": "en_prueba", "publicado": true }
```

---

### 5.4 Productos y variantes (panel dueño)

Todos los endpoints filtran por `request.user.negocio`. Un dueño no ve productos de otro negocio.

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/v1/productos/` | dueño | Lista productos del negocio (paginado, filtros). |
| POST | `/api/v1/productos/` | dueño | Crea producto (con variantes opcionales). |
| GET | `/api/v1/productos/{id}/` | dueño | Detalle de producto. |
| PATCH | `/api/v1/productos/{id}/` | dueño | Actualiza producto. |
| DELETE | `/api/v1/productos/{id}/` | dueño | Elimina/archiva producto (definir soft-delete si tiene pedidos). |
| POST | `/api/v1/productos/{id}/variantes/` | dueño | Agrega variante. |
| PATCH | `/api/v1/productos/{id}/variantes/{variante_id}/` | dueño | Actualiza variante (stock/color/talle). |
| DELETE | `/api/v1/productos/{id}/variantes/{variante_id}/` | dueño | Elimina variante (si no tiene pedidos asociados; si tiene, rechazar). |
| POST | `/api/v1/productos/{id}/imagenes/` | dueño | Registra imagen (URL ya subida a Cloudinary). |
| DELETE | `/api/v1/productos/{id}/imagenes/{imagen_id}/` | dueño | Quita imagen. |

**Query params (GET /productos/):** `?q=`, `?activo=true|false`, `?categoria=`, `?ordering=nombre|-created_at`.

**POST /api/v1/productos/**
```json
// Request
{
  "nombre": "Remera básica",
  "descripcion": "Algodón peinado",
  "precio": "5000.00",
  "categoria_id": 2,
  "activo": true,
  "variantes": [
    { "color": "Negro", "talle": "M", "stock": 10, "sku": "REM-NEG-M" },
    { "color": "Negro", "talle": "L", "stock": 5,  "sku": "REM-NEG-L" }
  ]
}

// Response 201
{
  "id": 12,
  "nombre": "Remera básica",
  "slug": "remera-basica",
  "descripcion": "Algodón peinado",
  "precio": "5000.00",
  "activo": true,
  "categoria": { "id": 2, "nombre": "Remeras" },
  "imagenes": [],
  "variantes": [
    { "id": 101, "color": "Negro", "talle": "M", "stock": 10, "sku": "REM-NEG-M" },
    { "id": 102, "color": "Negro", "talle": "L", "stock": 5,  "sku": "REM-NEG-L" }
  ],
  "created_at": "2026-10-15T12:30:00Z"
}
```
Validaciones: precio >= 0, stock >= 0, nombre requerido. Límite de productos según plan (`403/400` con código `limite_plan_alcanzado`).

**Notas de stock:**
- El stock vive en la variante.
- No permitir stock negativo.
- El descuento de stock ocurre al crear un pedido confirmado/pendiente según regla de negocio (definir: se descuenta al crear el pedido; se repone al cancelar/borrar).

---

### 5.5 Categorías (panel dueño)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/v1/categorias/` | dueño | Lista categorías del negocio. |
| POST | `/api/v1/categorias/` | dueño | Crea categoría. |
| PATCH | `/api/v1/categorias/{id}/` | dueño | Actualiza. |
| DELETE | `/api/v1/categorias/{id}/` | dueño | Elimina (si no tiene productos; si tiene, exigir reasignación o rechazar). |

```json
// POST request
{ "nombre": "Remeras", "activa": true }
// Response 201
{ "id": 2, "nombre": "Remeras", "slug": "remeras", "activa": true }
```

---

### 5.6 Pedidos (panel dueño)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/v1/pedidos/` | dueño | Lista pedidos del negocio. |
| GET | `/api/v1/pedidos/{id}/` | dueño | Detalle del pedido. |
| PATCH | `/api/v1/pedidos/{id}/` | dueño | Cambia estado / notas internas. |
| DELETE | `/api/v1/pedidos/{id}/` | dueño | Borra pedido (repone stock). |

**Query params:** `?estado=pendiente|confirmado|en_preparacion|enviado|entregado|cancelado`, `?desde=`, `?hasta=`, `?q=` (cliente/nombre/email).

**GET /api/v1/pedidos/{id}/ (200)**
```json
{
  "id": 101,
  "estado": "pendiente",
  "total": "10000.00",
  "moneda": "ARS",
  "created_at": "2026-10-15T12:30:00Z",
  "cliente": { "id": 5, "nombre": "Ana", "email": "ana@mail.com", "telefono": "+54911..." },
  "items": [
    {
      "id": 1,
      "variante_id": 101,
      "producto_nombre": "Remera básica",
      "color": "Negro",
      "talle": "M",
      "cantidad": 2,
      "precio_unitario": "5000.00",
      "subtotal": "10000.00"
    }
  ],
  "notas": "",
  "whatsapp_url": "https://wa.me/54911...?text=..."
}
```

**PATCH /api/v1/pedidos/{id}/**
```json
// Request
{ "estado": "confirmado" }
// Response 200 -> pedido actualizado
```
Transiciones válidas: definir máquina de estados simple (ej. `pendiente -> confirmado -> en_preparacion -> enviado -> entregado`; `pendiente/confirmado -> cancelado`). Rechazar transición inválida con `400`.

**DELETE /api/v1/pedidos/{id}/**
- Repone stock de cada variante del pedido (operación atómica/transacción).
- Si ya estaba borrado: `404`.
- Respuesta `204`.

---

### 5.7 Clientes (panel dueño)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/v1/clientes/` | dueño | Lista clientes del negocio. |
| GET | `/api/v1/clientes/{id}/` | dueño | Detalle + historial de pedidos. |

**GET /api/v1/clientes/**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    { "id": 5, "nombre": "Ana", "email": "ana@mail.com", "telefono": "+54911...", "pedidos_count": 3, "ultimo_pedido_at": "2026-10-15T12:30:00Z" }
  ]
}
```

---

### 5.8 Diseño / configuración de tienda (panel dueño)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/v1/tienda/config/` | dueño | Obtiene configuración visual/datos públicos de la tienda. |
| PATCH | `/api/v1/tienda/config/` | dueño | Actualiza colores, logo, banner, datos de contacto, plantilla. |

```json
// PATCH request
{
  "nombre_mostrado": "Zairux",
  "color_primario": "#111111",
  "color_secundario": "#F5F5F5",
  "logo_url": "https://res.cloudinary.com/...",
  "banner_url": "https://res.cloudinary.com/...",
  "whatsapp": "+5491112345678",
  "plantilla": "minimal"
}
```

---

### 5.9 Plan y suscripción (panel dueño)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/v1/mi-plan/` | dueño | Estado del plan/prueba del negocio. |
| POST | `/api/v1/mi-plan/checkout/` | dueño | Crea preferencia de pago en Mercado Pago y devuelve URL de checkout. |

**GET /api/v1/mi-plan/**
```json
{
  "plan": { "id": 1, "nombre": "Básico", "precio_mensual": "15000.00" },
  "estado": "en_prueba",
  "fecha_inicio_prueba": "2026-10-01T00:00:00Z",
  "fecha_vencimiento_prueba": "2026-10-31T00:00:00Z",
  "dias_restantes": 10,
  "suscripcion_activa": false
}
```

**POST /api/v1/mi-plan/checkout/**
```json
// Response 200
{ "checkout_url": "https://www.mercadopago.com.ar/checkout/v1/redirect?pref_id=..." }
```

---

### 5.10 Tienda pública (resuelta por subdominio)

Estos endpoints son **públicos** y se resuelven por el `Host` del request. Solo exponen datos del negocio activo y público. Si la tienda está suspendida/borrador, responder `403` con código `tienda_no_disponible` (salvo preview interno futuro).

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/v1/public/tienda/` | pública | Datos públicos de la tienda (nombre, branding, contacto). |
| GET | `/api/v1/public/categorias/` | pública | Categorías activas con productos visibles. |
| GET | `/api/v1/public/productos/` | pública | Catálogo público (paginado, filtros). |
| GET | `/api/v1/public/productos/{slug}/` | pública | Detalle de producto público. |
| POST | `/api/v1/public/pedidos/` | pública | Crea pedido desde checkout. |
| GET | `/api/v1/public/pedidos/{id}/confirmacion/` | pública (token de pedido) | Datos de confirmación del pedido (para pantalla "pedido enviado"). |

**GET /api/v1/public/productos/?categoria=remeras&q=&page=1**
- Solo productos `activo=true` y con stock visible según regla.
- No exponer costos internos ni datos de otros tenants.

**GET /api/v1/public/productos/{slug}/**
```json
{
  "id": 12,
  "nombre": "Remera básica",
  "slug": "remera-basica",
  "descripcion": "Algodón peinado",
  "precio": "5000.00",
  "imagenes": [{ "url": "https://res.cloudinary.com/...", "orden": 1 }],
  "variantes_disponibles": [
    { "id": 101, "color": "Negro", "talle": "M", "stock": 10 },
    { "id": 102, "color": "Negro", "talle": "L", "stock": 0 }
  ]
}
```

**POST /api/v1/public/pedidos/**
```json
// Request
{
  "cliente": {
    "nombre": "Ana",
    "email": "ana@mail.com",
    "telefono": "+5491112345678"
  },
  "items": [
    { "variante_id": 101, "cantidad": 2 }
  ],
  "notas": "Entregar por la tarde"
}

// Response 201
{
  "id": 101,
  "estado": "pendiente",
  "total": "10000.00",
  "whatsapp_url": "https://wa.me/5491112345678?text=...",
  "confirmacion_token": "<token-opaco>"
}
```
Reglas:
- Validar que todas las variantes pertenezcan al negocio del subdominio.
- Validar stock disponible; descontar stock de forma atómica (transacción + `select_for_update`).
- Si no hay stock suficiente: `400` con detalle por ítem.
- Calcular `total` en el servidor (no confiar en totales del cliente).
- Generar `whatsapp_url` en backend.

---

### 5.11 Cuenta de cliente final (opcional, por tienda)

La cuenta de cliente está scopeada al negocio (un mismo email puede existir en otra tienda; la identidad es por tienda).

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| POST | `/api/v1/public/auth/registro/` | pública | Registro de cliente en la tienda actual. |
| POST | `/api/v1/public/auth/login/` | pública | Login de cliente. |
| GET | `/api/v1/public/mi-cuenta/pedidos/` | cliente | Historial de pedidos del cliente autenticado. |
| GET | `/api/v1/public/mi-cuenta/pedidos/{id}/` | cliente | Detalle de un pedido propio. |

Nota: si se simplifica el MVP, el checkout como invitado es suficiente y estos endpoints pueden moverse a etapa posterior (mantenerlos en el contrato como "etapa 2" si se difieren).

---

### 5.12 Integraciones

#### Cloudinary (firma de subida)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| POST | `/api/v1/uploads/cloudinary/signature/` | dueño | Genera firma para subida directa desde frontend. |

```json
// Request
{ "resource_type": "image", "folder": "productos" }

// Response 200
{
  "signature": "...",
  "timestamp": 1730000000,
  "api_key": "...",
  "cloud_name": "...",
  "folder": "negocio-1/productos"
}
```
- El backend fuerza el `folder` con el `negocio_id` para aislar archivos por tenant.
- Validar cuota/límite del plan antes de firmar (o al registrar la imagen).

#### Mercado Pago (webhook)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| POST | `/api/v1/pagos/webhook/` | verificación MP (firma/secreto según integración) | Recibe notificaciones de pago. |

```json
// Request (ejemplo)
{ "type": "payment", "data": { "id": "123456" } }
```

Reglas:
- **Idempotente:** si `mp_payment_id` ya fue procesado, devolver `200` sin reprocesar.
- Verificar el pago consultando la API de Mercado Pago (no confiar solo en el payload).
- Validar `external_reference` (negocio/plan) antes de activar suscripción.
- Registrar el evento/pago en `Subscription`/historial.
- Responder rápido `200`; procesar con robustez ante reintentos.

---

### 5.13 Superadmin

Todos requieren rol `superadmin`.

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| GET | `/api/v1/admin/negocios/` | superadmin | Lista todos los negocios. |
| POST | `/api/v1/admin/negocios/` | superadmin | Crea negocio manualmente (alta por invitación/soporte). |
| GET | `/api/v1/admin/negocios/{id}/` | superadmin | Detalle de negocio. |
| PATCH | `/api/v1/admin/negocios/{id}/` | superadmin | Actualiza estado/configuración (extender prueba, suspender, reactivar). |
| GET | `/api/v1/admin/config/` | superadmin | Configuración global de plataforma. |
| PATCH | `/api/v1/admin/config/` | superadmin | Actualiza configuración global (días de prueba, avisos, límites). |
| GET | `/api/v1/admin/planes/` | superadmin | Lista planes. |
| POST | `/api/v1/admin/planes/` | superadmin | Crea plan. |
| PATCH | `/api/v1/admin/planes/{id}/` | superadmin | Edita plan. |
| DELETE | `/api/v1/admin/planes/{id}/` | superadmin | Desactiva/elimina plan (no si tiene suscripciones activas). |
| GET | `/api/v1/admin/metricas/` | superadmin | Métricas básicas (cantidad de negocios, activos, en prueba, vencidos). |

**GET /api/v1/admin/negocios/?q=&estado=en_prueba**
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "nombre": "Zairux",
      "subdominio": "zairux",
      "estado": "en_prueba",
      "plan": "Básico",
      "fecha_vencimiento_prueba": "2026-11-20T00:00:00Z",
      "created_at": "2026-10-01T00:00:00Z"
    }
  ]
}
```

**PATCH /api/v1/admin/negocios/{id}/**
```json
// Request (ejemplos)
{ "estado": "suspendido" }
{ "extender_prueba_dias": 15 }
{ "plan_id": 2 }
```
Acciones sensibles deben registrarse en log/auditoría (mínimo `updated_by`, `updated_at`).

**PATCH /api/v1/admin/config/**
```json
{
  "dias_prueba_default": 30,
  "max_tiendas_piloto": 10,
  "avisos_prueba_dias": [10, 5, 3, 1],
  "registro_publico_habilitado": true
}
```

---

## 6. Permisos por endpoint (resumen)

| Grupo | Permiso |
|---|---|
| `/health/` | AllowAny |
| `/api/v1/cron/*` | Token de cron |
| `/api/v1/auth/registro|login|refresh|verificar-email|recuperar-password|restablecer-password` | AllowAny |
| `/api/v1/auth/yo|logout|reenviar-verificacion` | IsAuthenticated |
| `/api/v1/onboarding/*` | IsAuthenticated + rol dueño |
| `/api/v1/productos|categorias|pedidos|clientes|tienda|mi-plan|uploads/*` | IsAuthenticated + rol dueño + negocio activo |
| `/api/v1/public/*` (lectura) | AllowAny + tenant resuelto por subdominio + tienda pública |
| `/api/v1/public/pedidos/` (crear) | AllowAny + tenant resuelto + tienda pública |
| `/api/v1/public/mi-cuenta/*` | IsAuthenticated + rol cliente + tenant coincide |
| `/api/v1/pagos/webhook/` | Validación de proveedor |
| `/api/v1/admin/*` | IsAuthenticated + rol superadmin |

## 7. Reglas de negocio a respetar en la API

- **Subdominio único** e indexado; normalizar a minúsculas; validar formato y reservados.
- **Publicar tienda**: si email no verificado, la tienda queda en borrador (no publicar).
- **Prueba vencida**: bloquear operaciones de gestión del panel (o solo publicar/nuevas operaciones) según definición de producto; siempre permitir ver estado del plan y pagar.
- **Tienda suspendida**: la tienda pública responde no disponible; el panel del dueño ve el estado.
- **Stock**: no negativo; descuento/reposición atómica en transacción.
- **Borrado de pedido**: repone stock.
- **Webhook MP idempotente**: no acreditar dos veces el mismo `mp_payment_id`.
- **Límites de plan**: validar max productos / max imágenes / max tiendas piloto al crear recursos.
- **Archivos/imágenes**: validar tipo y tamaño (máx. 5 MB por imagen en MVP).

## 8. Consideraciones de implementación (backend)

- Usar Django + DRF.
- Autenticación JWT con `djangorestframework-simplejwt` (o equivalente).
- Resolver tenant por middleware para rutas públicas de subdominio; para panel usar `request.user.negocio`.
- Centralizar el filtro por negocio (mixin/queryset base/manager) para evitar fugas.
- Usar transacciones en: creación de pedido + descuento de stock, borrado de pedido + reposición, procesamiento de webhook.
- Configurar CORS para el frontend React (dominio del panel).
- Variables sensibles solo por entorno (`.env`), nunca en código.
- Mantener `/health/` liviano (sin consultas pesadas).

## 9. Checklist de aceptación de la API (MVP)

- [ ] Endpoints de auth funcionan (registro/login/refresh/yo).
- [ ] Resolución de tenant por subdominio funciona en `/public/*`.
- [ ] Un dueño no puede listar/ver/modificar recursos de otro negocio (tests).
- [ ] CRUD de productos con variantes respeta stock >= 0.
- [ ] Crear pedido descuenta stock atómicamente; borrar pedido repone stock.
- [ ] Webhook de MP es idempotente.
- [ ] Subdominio ocupado devuelve error claro.
- [ ] Tienda suspendida/no disponible responde 403 en público.
- [ ] Paginación presente en listados.
- [ ] Errores con formato uniforme.

## 10. Mapa de integración frontend/backend

**Última revisión:** 2026-12-30. Se comparó `main` (incluido el merge del PR #16), el código local y el tablero de Trello en vivo. Los estados de Trello son una fotografía de esta revisión y deben actualizarse cuando cambien las tarjetas.

### Cómo leer los estados

- **Trello** muestra en qué lista está cada tarea al momento de la revisión.
- **Código** indica lo encontrado en este repositorio al revisar rutas y pantallas.
- **Contrato** describe lo acordado o planificado en este documento. Que una ruta aparezca aquí no significa que ya esté implementada.
- Una pantalla marcada **visual** existe, pero todavía no intercambia datos reales con la API.

| Función | Tarjetas / estado en Trello | Backend en el código local | Frontend en el código local | Siguiente paso de integración |
|---|---|---|---|---|
| Base, infraestructura y multi-tenant (E1/E2) | Mayormente en “Listo (mergeado)” | Existen configuración Django, healthcheck, modelo/tenant y middleware. | Existe base React/Vite y navegación del panel. | Mantener como cimiento; no confundir infraestructura lista con funciones del comercio terminadas. |
| Autenticación del dueño (G02) | Backend: “Listo (mergeado)”. Frontend: “En curso”. | Registrados `POST /api/v1/auth/registro/`, `login/`, `refresh/`, `logout/`, `recuperar-password/`, `restablecer-password/`, `cambiar-password/`, `verificar-email/`, `reenviar-verificacion/` y `GET /api/v1/auth/yo/`. | Registro llama a `POST /api/v1/auth/registro/` sin invitación y maneja carga, éxito y error. Login aún no llama a la API; las rutas del panel todavía no están protegidas por sesión y muestran datos de ejemplo. | Conectar login y acordar manejo/renovación de sesión. Luego avanzar por verificación de email y recuperación de contraseña. |
| Recuperación y cambio de contraseña (G02) | Incluidos en G02 frontend, que está “En curso”. | Las rutas de recuperar, restablecer y cambiar contraseña están registradas. | Los formularios y flujos todavía no están conectados a esos endpoints. | Implementar y recorrer cada flujo contra el backend local; revisar cookies y respuestas del contrato. |
| Onboarding y creación inicial de tienda (G03) | Backend: “En curso”. Frontend: “Backlog Frontend (API)”. | No hay grupo de rutas de onboarding registrado en `backend/config/urls.py`. | No se encontró un flujo de onboarding en las rutas activas de `frontend/src/App.jsx`. | Antes de conectar, resolver la ubicación de las operaciones de elegir plantilla y publicar; ver “Diferencias pendientes entre tarjetas y contrato”. |
| Negocio, ajustes e inicio del panel (G04) | Backend y frontend en backlog. | Hay modelo de negocio, pero no rutas API de ajustes/resumen del panel registradas. | Hay pantalla de inicio de panel de ejemplo. | Definir endpoints y reemplazar datos de muestra cuando el backend esté listo. |
| Categorías (G05) | Backend y frontend en backlog. | Sin rutas API de categorías registradas. | No se encontró una vista dedicada de categorías en las rutas activas. | Definir CRUD, conexión de pantalla y pruebas de aislamiento por negocio. |
| Productos y variantes por curva (G06) | Backend y frontend en backlog. | Sin rutas API de productos registradas. | `ProductsPage.jsx` existe como vista de ejemplo. | Acordar campos/variantes y conectar listado y operaciones de productos. |
| Imágenes y Cloudinary (G07) | Backend y frontend en backlog. | Sin ruta de firma/subida Cloudinary registrada. | Sin integración de subida encontrada. | Implementar firma y límites en backend; conectar carga desde frontend. |
| Pedidos del panel y checkout (G08/G13) | Pedidos del panel y checkout en backlog. | Sin rutas registradas para pedidos del panel o checkout público. | `OrdersPage.jsx` existe como vista de ejemplo. | Definir el flujo público y el administrativo por separado; conectar ambos con stock y tenant. |
| Clientes y cuenta de cliente (G09/G14) | Backlog. | Sin rutas registradas para clientes del panel o cuenta de cliente. | `CustomersPage.jsx` existe como vista de ejemplo. | Definir alcance, privacidad por negocio y endpoints antes de conectar. |
| Diseño y tienda pública (G10/G12) | Backlog de backend; la vista de diseño también está en backlog frontend. | Sin rutas públicas de tienda ni endpoints de diseño registrados. | `DesignPage.jsx` existe como vista de ejemplo; no se encontró una tienda pública conectada. | Acordar resolución por subdominio y conectar branding/catálogo público. |
| Plan, suscripción y tareas operativas (G01/G11) | Backlog. | No hay rutas de plan ni tarea operativa correspondientes registradas. | `PlanPage.jsx` existe como vista de ejemplo. | Definir estados y permisos; conectar pantalla, API y tarea programada. |
| Superadmin (G15/G16/G17/G18) | G15/G16/G18 en backlog; G17 en “Bloqueado / Decisión”. | No hay rutas de superadmin registradas. | No se encontraron rutas de superadmin en `frontend/src/App.jsx`. | Mantener G17 diferida fuera del MVP; acordar permisos y luego implementar el resto por función. |
| Webhook de Mercado Pago (G19) | Backend en backlog. | No hay ruta de webhook registrada. | No aplica una pantalla de usuario para el webhook. | Implementar recepción idempotente y verificación del pago cuando se aborde suscripciones. |
| CI del frontend (E1) | “Bloqueado / Decisión” en Trello. | CI backend figura en listo en Trello. | El repositorio tiene comandos npm, pero hay que revisar/definir el flujo de CI frontend. | Resolver el bloqueo en Trello y enlazar el workflow/PR cuando exista. |

### Diferencias pendientes entre tarjetas y contrato

Estas diferencias son decisiones de contrato, no endpoints implementados. No se debe conectar una pantalla a una de estas rutas hasta que backend y frontend acuerden la forma final y actualicen ambos lugares en el mismo cambio.

| Grupo | Diferencia que hay que resolver |
|---|---|
| G03/G04 | El contrato ubica publicar en `/onboarding/publicar/`; G04 backend propone `/negocio/publicar/`. El contrato también define elegir plantilla, que no aparece en las tarjetas G03. Acordar ruta, responsable y tarjeta. |
| G04 | La tarjeta exige al menos un producto activo para publicar; el detalle del contrato dice que se puede publicar sin productos y avisar. Elegir una sola regla. |
| G06 | Las tarjetas describen productos por curva y recursos `/colores/`; el contrato todavía describe variantes por color/talle y usa `/variantes/`. Acordar el modelo y las rutas antes de implementar. |
| G07 | La tarjeta incluye reordenar imágenes con `/imagenes/orden/`; esa operación no aparece en el catálogo del contrato. |
| G08 | La tarjeta propone cancelar y obtener ticket, y prohíbe borrar pedidos. El contrato todavía contempla `DELETE /pedidos/{id}/` y no enumera las rutas de cancelar ni ticket. |
| G10/G11 | La tarjeta G10 incluye `/tienda/contenido/`, ausente del contrato; G11 frontend incluye `GET /mi-plan/pagos/`, también ausente. |
| G13 | La tarjeta nombra `/pedido/datos/`, pero el contrato describe la creación pública en `/public/pedidos/`. Acordar si son nombres distintos para un servicio y su endpoint o una sola ruta pública. |
| G15/G16 | G15 propone `/auth/admin/login/` y `/auth/admin/2fa/`, que faltan en el catálogo. G16 propone rutas de acción y auditoría, mientras el contrato describe un `PATCH` general y no enumera auditoría. |
| Superadmin | Las tarjetas globales repiten el test “la tienda A no ve datos de la tienda B”. Reemplazarlo por pruebas de permisos y aislamiento adecuadas al rol superadmin; ese rol sí opera sobre varios negocios. |

En Trello, la tarjeta E3 de pantallas fue archivada porque sus páginas de autenticación ya están incluidas en G02 y su pantalla de acceso superadmin está cubierta por G15. La invitación para crear cuentas de dueños permanece fuera del MVP; no debe confundirse con futuras invitaciones administradas desde superadmin (G17).

### Primer recorrido conectado: registro

1. `RegisterPage.jsx` recoge nombre, email, contraseña y aceptación de términos.
2. `src/lib/api.js` envía `POST /api/v1/auth/registro/` con JSON a través del proxy de Vite en desarrollo.
3. Django valida los campos en `RegistroSerializer` y crea la cuenta en `RegistroView`.
4. Django devuelve `201 Created` con los datos del usuario y programa el envío de verificación.
5. React muestra carga, error o confirmación. El registro crea la cuenta del dueño; todavía no crea el negocio ni implementa la pantalla que consume el enlace de verificación.

El registro está conectado en código y se probó manualmente en el PR #16 creando una cuenta sin invitación. El PR indica que no se ejecutaron tests automáticos. El MVP mantiene registro abierto; todavía no crea el negocio ni implementa la pantalla que consume el enlace de verificación. El siguiente flujo para G02 frontend es conectar el login; su endpoint y pantalla ya existen, pero aún no están conectados.

### Regla para mantener sincronizado este mapa

Al completar una función, actualicen en el mismo PR el contrato si cambió, este mapa con el estado real, y la tarjeta de Trello con el enlace al PR. Muevan una tarjeta a “Listo (mergeado)” cuando la implementación esté revisada y fusionada. Actualicen el estado de cada lado por separado: endpoint implementado, pantalla conectada y recorrido comprobado son hitos distintos.
