# DOCUMENTO MAESTRO DE DESARROLLO

**Proyecto:** Tienda Digital (SaaS Multi-tenant)  
**Versión:** 1.0 | **Estado:** Apto para inicio de desarrollo  
**Autores:** Equipo de Tienda Digital | **Fecha:** Octubre 2026

**Índice de Contenidos**

1. Ficha del Proyecto

2. Stack Tecnológico Aprobado

3. Roles y Permisos

4. Arquitectura General y Diagrama de Componentes

5. Flujo de Vistas (Mapa de Navegación)

6. Inventario Completo de Vistas y Rutas

7. Contrato de API (Endpoints y JSON)

8. Modelo de Datos, DER y Tablas Relacionales

9. Integraciones Externas (Cloudinary, Brevo, Mercado Pago, WhatsApp)

10. Roadmap por Etapas y Criterios de Salida

11. Límites de Recursos (Plan Gratuito)

12. Casos Alternativos y Manejo de Errores

13. Checklist de Inicio de Desarrollo

**1. Ficha del Proyecto**

| Resumen Ejecutivo del MVP Nombre: Tienda Digital Tipo: SaaS Multi-tenant para la creación de tiendas online. Cliente Cero (Piloto): Zairux Indumentaria. Objetivo del MVP: Permitir que 10 negocios creen su tienda, carguen productos con curva, reciban pedidos por WhatsApp y gestionen su stock, con un panel de administración y un superadmin para la gestión de suscripciones. Infraestructura: 100% en planes gratuitos (excepto el dominio .com.ar). |
| --- |

**2. Stack Tecnológico Aprobado**

| Componente | Tecnología | Proveedor | Estado | Notas Técnicas |
| --- | --- | --- | --- | --- |
| Backend | Django + Django REST Framework | Render (Free) | ✅ Aprobado | Usar conexión pooled de Neon para la app y directa para migraciones. El servicio duerme a los 15 min. |
| Frontend Público | Plantillas Django (HTML/CSS) | Render (mismo servicio) | ✅ Aprobado | Reutiliza el código de Zairux. Buen SEO. |
| Frontend Panel | React (SPA) | Vercel (Hobby) | ✅ Aprobado | Pendiente verificar uso comercial en plan gratuito. |
| Base de Datos | PostgreSQL | Neon.tech (Free) | ✅ Aprobado | 1 GB de almacenamiento. Pooled connection string. |
| Imágenes | Cloudinary | Cloudinary (Free) | ✅ Aprobado | 25 créditos/mes. Subida firmada desde el backend. |
| Mails | Brevo | Brevo (Free) | ✅ Aprobado | 300 mails/día. Pendiente verificar remitente propio. |
| Tareas Programadas | cron-job.org | cron-job.org | ✅ Aprobado | Ping a /health/ cada 14 min y a /api/cron/check-trials/ 1 vez al día. |
| DNS | Cloudflare + Dominio .com.ar | Cloudflare / NIC.ar | ⚠️ Pendiente | Verificar wildcard para subdominios en plan gratuito. |
| Cobros | Mercado Pago Checkout Pro | Mercado Pago | ✅ Aprobado | Integración en Etapa 6. Comisiones del 1,49% al 6,99% + IVA. |

**3. Roles y Permisos**

| Rol | Descripción | Acceso |
| --- | --- | --- |
| Visitante | Usuario no autenticado. | Landing Page, Tienda Pública, Registro. |
| Dueño (Tenant) | Comerciante autenticado. | Panel de administración de su tienda. |
| Cliente Final (C/C) | Comprador en la tienda pública. | Carrito, Checkout, Mis Pedidos (de esa tienda). |
| Superadmin | Administrador de la plataforma. | Panel global de negocios, configuración y planes. |

**4. Arquitectura General y Diagrama de Componentes**

El sistema es un monolito híbrido diseñado para maximizar el rendimiento y minimizar costos operativos:

**Tienda Pública (SSR):** Se sirve con plantillas de Django (Server-Side Rendering) para garantizar SEO y velocidad de carga.

**Panel del Dueño y Superadmin (SPA):** Aplicación en React que consume una API REST construida con Django REST Framework.

**Resolución Multi-tenant (multiusuario):** Se resuelve por subdominio. El backend identifica el negocio dinámicamente a partir del encabezado Host de la petición HTTP.

**Diagrama de Componentes (Código Mermaid)**

> *[Diagrama incluido en el documento original (no extraíble como texto).]*

**5. Flujo de Vistas (Mapa de Navegación)**

**Diagrama de Flujo Completo (Código Mermaid)**

> *[Diagrama incluido en el documento original (no extraíble como texto).]*

**6. Inventario Completo de Vistas y Rutas**

**Bloque 1: Registro y Onboarding (Dueño)**

| Nº | Vista | Ruta | Rol | Datos que muestra | Acciones | Errores esperados |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Landing | / | Visitante | Hero, features, precios. | CTA a /registro y /login. | — |
| 2 | Crear Cuenta | /registro | Visitante | Formulario. | Crear usuario. | Email ya registrado. |
| 3 | Login | /login | Visitante | Formulario. | Autenticar. | Credenciales inválidas. |
| 4 | Verificar Email | /verificar | Dueño | Mensaje de aviso. | Reenviar email. | Token vencido. |
| 5 | Datos Negocio | /onboarding/negocio | Dueño | Formulario. | Validar subdominio. | Subdominio ocupado. |
| 6 | Elegir Plantilla | /onboarding/plantilla | Dueño | Grilla de opciones. | Guardar preferencia. | — |
| 7 | Primer Producto | /onboarding/producto | Dueño | Formulario. | Crear producto. | Datos incompletos. |
| 8 | Publicar Tienda | /onboarding/publicar | Dueño | Resumen. | Publicar. | Email sin verificar (queda en borrador). |

**Bloque 2: Panel del Dueño (React / API DRF)**

| Nº | Vista | Ruta | Rol | Datos que muestra | Acciones | Errores esperados |
| --- | --- | --- | --- | --- | --- | --- |
| 9 | Inicio Panel | /panel | Dueño | Días de prueba, pedidos recientes. | Navegación. | — |
| 10 | Lista Productos | /panel/productos | Dueño | Tabla de productos. | Nuevo, editar, eliminar. | — |
| 11 | Editar Producto | /panel/productos/:id | Dueño | Formulario completo. | Guardar (curva, colores, talles, fotos). | Stock negativo, imagen > 5MB. |
| 12 | Lista Pedidos | /panel/pedidos | Dueño | Tabla con filtros. | Ver detalle. | — |
| 13 | Detalle Pedido | /panel/pedidos/:id | Dueño | Ítems, cliente, total. | Cambiar estado, WhatsApp, borrar (repone stock). | Pedido ya borrado. |
| 14 | Clientes | /panel/clientes | Dueño | Tabla de clientes. | Ver historial. | — |
| 15 | Diseño Tienda | /panel/diseno | Dueño | Previsualización. | Guardar colores, logo. | — |
| 16 | Mi Plan | /panel/plan | Dueño | Estado de prueba. | Pagar con Mercado Pago. | Prueba vencida. |
| ALT | Prueba Vencida | /panel/plan | Dueño | Pantalla de bloqueo. | Pagar ahora. | — |

**Bloque 3: Tienda Pública (Django Templates)(checkear: cuantos servicio va utilizar)**

| Nº | Vista | Ruta | Rol | Datos que muestra | Acciones | Errores esperados |
| --- | --- | --- | --- | --- | --- | --- |
| 17 | Inicio Tienda | / (en subdominio) | Visitante | Banner, destacados. | Navegar. | Tienda suspendida. |
| 18 | Categoría | /categoria/:slug | Visitante | Grilla con filtros. | Filtrar. | Categoría no existe. |
| 19 | Producto | /producto/:slug | Visitante | Fotos, curva, colores. | Agregar al carrito. | Sin stock. |
| 20 | Carrito | /carrito | Visitante | Ítems, subtotal. | Modificar, finalizar. | Carrito vacío. |
| 21 | Pedido Enviado | /pedido/confirmado | Visitante | Ticket. | Enviar WhatsApp. | — |
| 22 | Login Cliente | /cliente/login | Cliente | Formulario. | Autenticar. | Credenciales inválidas. |
| 23 | Mis Pedidos | /cliente/pedidos | Cliente | Historial. | Ver estado. | — |
| ALT | Tienda Suspendida | /* | Visitante | Error 403. | — | — |

**Bloque 4: Superadmin (React / API DRF)**

| Nº | Vista | Ruta | Rol | Datos que muestra | Acciones | Errores esperados |
| --- | --- | --- | --- | --- | --- | --- |
| 24 | Lista Negocios | /admin/negocios | Superadmin | Tabla de tenants. | Buscar, administrar. | — |
| 25 | Detalle Negocio | /admin/negocios/:id | Superadmin | Datos del tenant. | Extender, suspender, baja. | — |
| 26 | Configuración | /admin/config | Superadmin | Formulario global. | Guardar días de prueba, avisos. | — |
| 27 | Planes | /admin/planes | Superadmin | Tabla de planes. | Crear, editar. | — |

**7. Contrato de API (Endpoints y JSON)**

Todas las rutas de la API van precedidas por /api/v1/. La autenticación se realiza vía JWT (Bearer Token) para el panel de React.

**Autenticación**

| POST /api/v1/auth/login/ Request:  { "email": "juan@email.com", "password": "..." } Response (200): { "access": "jwt...", "refresh": "jwt...", "tenant_id": 1, "rol": "dueno" } |
| --- |

**Productos**

| GET /api/v1/productos/ Response (200): [ { "id": 1, "nombre": "Remera", "precio": 5000, "stock": 20, "variantes": [...] } ]  POST /api/v1/productos/ Request:  { "nombre": "Remera", "precio": 5000, "variantes": [{"color": "Negro", "talle": "M", "stock": 10}] } Response (201): { "id": 2, "nombre": "Remera", ... } |
| --- |

**Pedidos**

| POST /api/v1/pedidos/  (desde la tienda pública) Request:  { "cliente": {"email": "...", "telefono": "..."}, "items": [{"variante_id": 1, "cantidad": 2}] } Response (201): { "id": 101, "total": 10000, "estado": "pendiente", "whatsapp_url": "https://wa.me/..." }  PATCH /api/v1/pedidos/:id/ Request:  { "estado": "confirmado" } Response (200): { "id": 101, "estado": "confirmado" } |
| --- |

**Mercado Pago (Webhook) (REVISAR)**

| POST /api/v1/pagos/webhook/ Request (de MP): { "type": "payment", "data": { "id": "123456" } } Lógica: Consultar el pago a MP, verificar external_reference (tenant_id), activar suscripción y registrar en Subscription. |
| --- |

**8. Modelo de Datos, DER y Tablas Relacionales**

Todas las tablas operativas incluyen tenant_id como ForeignKey para garantizar el aislamiento de datos. En Django se implementa con un Manager personalizado que filtra automáticamente por el tenant activo en el request.

**Diagrama Entidad-Relación (Código Mermaid)**

> *[Diagrama incluido en el documento original (no extraíble como texto).]*

**Diccionario de Entidades Principales ()**

| Entidad | Campos Principales | Relaciones y Restricciones |
| --- | --- | --- |
| TENANT | id (PK), nombre, subdominio (UK), estado, fecha_vencimiento_prueba, plan_id (FK) | Núcleo multi-tenant. Subdominio único indexado. |
| USER | id (PK), email (UK), password, rol, tenant_id (FK) | Pertenece a un Tenant (excepto Superadmin). |
| PLAN | id (PK), nombre, precio_mensual, limite_productos, limite_imagenes | Define cuotas y límites operativos de suscripción. |
| PRODUCT | id (PK), tenant_id (FK), nombre, precio, activo | Aislado por tenant_id. Agrupa variantes. |
| PRODUCT_VARIANT | id (PK), producto_id (FK), color, talle, stock | Controla curva de talles/colores y stock real. |
| CUSTOMER | id (PK), tenant_id (FK), email, telefono | Comprador registrado o recurrente de una tienda. |
| ORDER | id (PK), tenant_id (FK), cliente_id (FK), estado, total, fecha_creacion | Cabecera del pedido realizado en tienda pública. |
| ORDER_ITEM | id (PK), pedido_id (FK), variante_id (FK), cantidad, precio_unitario | Detalle de ítems descontados del stock. |
| SUBSCRIPTION | id (PK), tenant_id (FK), plan_id (FK), estado, fecha_inicio, fecha_fin, mp_payment_id | Historial de pagos y vigencia en Mercado Pago. |

**9. Integraciones Externas**

**Cloudinary:** El backend expone POST /api/v1/cloudinary/signature/ que devuelve { "signature": "...", "timestamp": 123, "api_key": "..." }. El frontend sube la imagen directamente a Cloudinary usando esa firma. El backend guarda únicamente la URL resultante.

**Brevo:** Se envían 6 mails automáticos transaccionales: Bienvenida, Aviso 10 días, Aviso 5 días, Aviso 3 días, Aviso 1 día y Vencimiento. Se implementa mediante la API v3 de Brevo.

**cron-job.org (Tarea 1 - Keep-Alive):** GET https://tiendadigital.onrender.com/health/ cada 14 minutos para mantener despierto el servicio gratuito de Render.

**cron-job.org (Tarea 2 - Control de Trials):** POST https://tiendadigital.onrender.com/api/v1/cron/check-trials/ todos los días a las 08:00 hs para revisar vencimientos y disparar notificaciones por mail.

**Mercado Pago:** Flujo Checkout Pro. El webhook debe ser estrictamente idempotente (verificar mp_payment_id antes de procesar cualquier acreditación).

**WhatsApp:** No requiere API de servidor. Se genera dinámicamente un enlace https://wa.me/{telefono}?text={resumen_codificado} y se presenta al cliente en la pantalla de Pedido Enviado.

**10. Roadmap por Etapas y Criterios de Salida**

| Etapa | Descripción | Criterio de Salida |
| --- | --- | --- |
| Etapa 1 | Preparación: Copia de Neon, rama Git, entorno de ensayo, tests en verde. | Copia restaurada, tests pasan sin errores. |
| Etapa 2 | Modelo multi-tenant: Migraciones de Tenant, User, Plan. | Tests de fuga pasan (un tenant no ve datos de otro). |
| Etapa 3 | API de Auth y Productos (DRF). | Endpoints documentados y funcionales. |
| Etapa 4 | React: Panel del Dueño (Productos, Pedidos, Clientes). | CRUD completo operando contra la API. |
| Etapa 5 | Adaptar Zairux (Django Templates) a multi-tenant. | Tienda pública carga productos del tenant correcto. |
| Etapa 6 | Integraciones: Cloudinary, Brevo, cron-job.org, Mercado Pago. | Subida de imágenes, mails de prueba y pago sandbox exitoso. |
| Etapa 7 | Superadmin (React + API). | Gestión de tenants y configuración global operativa. |
| Etapa 8 | Pruebas de fuga y Piloto con 10 tiendas. | Aislamiento verificado, piloto funcionando en producción. |

**11. Límites de Recursos (Plan Gratuito)**

| Recurso | Límite | Acción al superar |
| --- | --- | --- |
| Neon (PostgreSQL) | 1 GB | Bloqueo de escritura, aviso inmediato al Superadmin. |
| Render (Backend) | 750 h/mes | Servicio duerme tras inactividad; cold start de ~60s. |
| Cloudinary | 25 créditos/mes | Aviso al dueño y bloqueo preventivo de nuevas subidas. |
| Brevo | 300 mails/día | Los mails excedentes se encolan para el día siguiente. |
| Tiendas (Piloto) | 10 tenants (dueños) | Bloqueo de nuevos registros públicos hasta habilitar planes pagos. |

**12. Casos Alternativos y Manejo de Errores**

| Caso | Pantalla | Mensaje / Acción |
| --- | --- | --- |
| Subdominio ocupado | Onboarding paso 1 | Error inline rojo: "Subdominio no disponible". |
| Email sin verificar | Publicar tienda | La tienda queda en estado borrador, aviso al dueño. |
| Prueba vencida | Panel del dueño | Pantalla de bloqueo con CTA directo a Mercado Pago. |
| Tienda suspendida | Tienda pública | Página de Error 403 personalizado. |
| Pago rechazado | Mi Plan | Mensaje de error claro con botón para reintentar. |
| Webhook duplicado | Backend | Ignorar silenciosamente si el payment_id ya fue procesado. |

**13. Checklist de Inicio de Desarrollo**

☐  Verificar wildcard SSL en Render (plan gratuito).

☐  Verificar términos de uso comercial en Vercel Hobby.

☐  Verificar remitente propio en Brevo (plan gratuito).

☐  Verificar Cloudflare con dominio .com.ar.

☐  Copia de seguridad de Neon restaurada en entorno de ensayo.

☐  Rama Git feature/multi-tenant creada.

☐  Tests actuales de Zairux en verde.

☐  Firma de aprobación de equipo de (pendiente).