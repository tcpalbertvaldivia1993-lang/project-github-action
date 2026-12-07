# Guía: crear la base de datos en Neon

[Neon](https://neon.tech) es Postgres *serverless*. El plan gratuito basta para este proyecto.
Además permite **ramas de base de datos** (como las ramas de git), que usaremos con
GitHub Actions en los capítulos 6 y 13.

> 🔐 La cadena de conexión contiene tu contraseña. Va **solo** en tu `.env` local (ignorado
> por git) y, más adelante, en *GitHub Secrets*. Nunca en el repositorio, en un issue ni en un chat.

## 1. Crear la cuenta y el proyecto

1. Entra en <https://console.neon.tech> y regístrate (puedes usar tu cuenta de GitHub).
2. **Create project**:
   - *Project name*: `hub-insights`
   - *Postgres version*: la que venga por defecto
   - *Region*: la más cercana a ti (por ejemplo, *AWS Europe Central 1 (Frankfurt)*)
3. Neon crea la rama `main`, el rol propietario y una base de datos por defecto (`neondb`).

## 2. Crear la base de datos `hub_insights`

En el panel del proyecto: **Databases → New database**, con el nombre `hub_insights` y el
propietario por defecto. También puedes crearla desde el **SQL Editor**:

```sql
CREATE DATABASE hub_insights;
```

No hace falta crear las tablas: la ingesta ejecuta `sql/schema.sql`, que es idempotente.

## 3. Copiar la cadena de conexión

1. Pulsa **Connect** en el panel del proyecto.
2. Elige la rama `main`, la base de datos `hub_insights` y activa **Connection pooling**.
3. Copia la cadena. Tiene esta forma:
   `postgresql://USER:PASSWORD@ep-xxxx-pooler.REGION.aws.neon.tech/hub_insights?sslmode=require`
4. En la raíz del repo:

   ```bash
   cp .env.example .env
   # edita .env y pega la cadena en DATABASE_URL
   ```

## 4. Primera ingesta

```bash
source .venv/bin/activate
python -m hub_insights.ingest --limit 500
```

Comprueba los datos en el **SQL Editor** de Neon:

```sql
SELECT status, models_count, triggered_by, started_at FROM ingestion_runs ORDER BY id DESC;
SELECT snapshot_date, count(*) FROM model_snapshots GROUP BY 1;
SELECT model_id, downloads, likes FROM model_snapshots ORDER BY rank LIMIT 10;
```

Si vuelves a ejecutar la ingesta **el mismo día**, la foto se actualiza y no se duplica.
Si la ejecutas **otro día**, se añade una foto nueva y el notebook `03_tendencias`
muestra el crecimiento.

## 5. (Opcional) Rama `dev` para pruebas

En **Branches → Create branch**, crea `dev` a partir de `main`. Su cadena de conexión
(desde **Connect**, eligiendo la rama `dev`) puede ir en `TEST_DATABASE_URL` para ejecutar
los tests de integración, que **borran y recrean** las tablas:

```bash
pytest -m integration
```

### Cómo usaremos Neon en los próximos capítulos

| Capítulo | Uso |
|---|---|
| 6 | `DATABASE_URL` como *secret* de los environments `staging` (rama `dev`) y `production` (rama `main`) |
| 8 | Ingesta diaria programada (`schedule`) para acumular fotos |
| 13 | Una rama de Neon efímera por cada pull request (`neondatabase/create-branch-action`) |
