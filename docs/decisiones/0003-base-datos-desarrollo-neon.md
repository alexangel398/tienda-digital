# 0003 · Base de datos de desarrollo en Neon

Fecha: 26/12/2026 · Estado: aprobada

## Decisiones
- **Neon para desarrollo, staging y producción**, siempre con **ramas separadas**:
  - `main`: producción (no se usa para desarrollo).
  - `staging`: staging (Render).
  - `dev-<integrante>`: una rama de desarrollo por integrante que trabaje en el backend (por ejemplo `dev-alex`, `dev-julian`).
- **Cada integrante** configura su `.env` local con el `DATABASE_URL` de su rama de desarrollo. La URL nunca se commitea (`.env` está ignorado).
- **Conexiones:** para migraciones locales usar la URL **directa** de Neon (host sin `-pooler`). La app desplegada en Render usa la URL **pooled** (host con `-pooler`) para sus conexiones normales.
- **CI:** GitHub Actions usa un PostgreSQL 16 efímero como servicio (no Neon), definido en `.github/workflows/backend-ci.yml`.

## Consecuencias
- Nunca se corre `migrate` ni pruebas contra la rama de producción.
- Si una rama de desarrollo se desactualiza, se puede recrear desde `main` o resetear; no contiene datos productivos.
- El `DATABASE_URL` de Neon incluye `sslmode=require` (y puede incluir `channel_binding=require`); `dj-database-url` los pasa a `OPTIONS` de la conexión.
