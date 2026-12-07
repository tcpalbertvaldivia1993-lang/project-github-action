# Capítulo 1 · The Basics

## Conceptos del libro

- **¿Qué es GitHub Actions?** Es dos cosas a la vez:
  - una **plataforma de automatización** que reacciona a *eventos* del repositorio
    (push, pull request, issues, un horario, una llamada manual…) ejecutando *workflows*;
  - un **framework** con piezas reutilizables (*actions*) y un formato declarativo (YAML).
- **Casos de uso:** CI/CD (compilar, probar y desplegar), pero también automatizar
  cualquier tarea: en este proyecto, **descargar datos de una API cada día y cargarlos en una
  base de datos**.
- **Starter workflows:** plantillas que GitHub sugiere según el lenguaje del repo (cap. 4).
- **Actions Marketplace:** catálogo de actions reutilizables (cap. 3). Neon, por ejemplo,
  publica actions para crear ramas de base de datos (cap. 13).
- **Costes:**
  - *Modelo gratuito:* los repositorios **públicos** usan los runners estándar alojados en
    GitHub gratis. Por eso este repo es público.
  - *Modelo de pago:* los repos privados tienen una cuota de minutos y de almacenamiento
    según el plan. Linux consume 1×, Windows 2× y macOS 10× (consulta la página actual de
    facturación de GitHub). Los artifacts y las cachés consumen almacenamiento.
- **¿Cuándo tiene sentido pasarse a Actions?** Cuando el código ya vive en GitHub, se quieren
  aprovechar las actions públicas, crear actions propias y tener la automatización junto al
  código.

## Qué se aplicó en el proyecto

Antes de automatizar algo hace falta algo que automatizar. Este es el "producto":

```
┌────────────────────┐   HTTP/JSON    ┌──────────────────┐   SQL (psycopg)   ┌──────────────┐
│ Hugging Face Hub   │ ─────────────▶ │ hub_insights     │ ────────────────▶ │ Neon         │
│ /api/models        │   paginado     │ .ingest          │   upsert diario   │ (Postgres)   │
└────────────────────┘                └──────────────────┘                   └──────┬───────┘
                                                                                     │
                                         notebooks/ (pandas + matplotlib) ◀──────────┘
```

| Pieza | Qué hace | Cómo la usarán los workflows |
|---|---|---|
| `hf_client.py` | Descarga modelos con paginación, reintentos y token opcional | Paso de extracción (caps. 7-8) |
| `transform.py` | JSON → filas normalizadas | Tests unitarios en CI (cap. 4) |
| `db.py` + `sql/schema.sql` | Esquema idempotente y *upserts* en Neon | Secrets y environments (cap. 6) |
| `ingest.py` | CLI `python -m hub_insights.ingest [--limit N] [--dry-run]` | Workflow de ingesta diaria (cap. 8) |
| `analysis.py` | KPIs; lee de Neon o de la muestra `data/sample_models.json` | Notebooks ejecutables en CI **sin** base de datos |
| `notebooks/` | Ingesta, exploración con `assert`, tendencias | `nbmake`/`papermill` + artifacts HTML (caps. 4, 7) |
| `tests/` | Unitarios con HTTP simulado (`responses`); integración opcional con Postgres | CI en cada push y PR (cap. 4) y servicios (cap. 13) |

Decisiones pensadas para la automatización:
- **Configuración por variables de entorno** (`DATABASE_URL`, `HF_TOKEN`, `HF_LIMIT`):
  en local salen del archivo `.env`, y en Actions saldrán de `secrets` y `vars`.
- **`--dry-run` y la muestra offline:** el CI puede probar todo sin tocar la base de datos real.
- **Idempotencia:** repetir la ingesta el mismo día no duplica datos. Esto será importante cuando
  un workflow se relance (cap. 10).
- **`ingestion_runs`** registra cada ejecución con `triggered_by = local | github-actions`.

## Cómo comprobarlo

```bash
pip install -e ".[dev]"
pytest                                        # unitarios (los de integración se saltan)
pytest --nbmake notebooks/                    # notebooks completos (usa la muestra o Neon)
ruff check . && ruff format --check .
python -m hub_insights.ingest --dry-run --limit 50   # API real, sin base de datos
```

Después sigue [docs/neon.md](../neon.md) para crear la base de datos y lanzar la primera ingesta real.

En GitHub: el repositorio existe y la pestaña **Actions** está vacía. El primer workflow llega
en el capítulo 2.

## Ejercicios propuestos

1. Explora en el navegador
   <https://huggingface.co/api/models?sort=likes&direction=-1&limit=5> y cambia `sort`.
2. Ejecuta `curl -sI "https://huggingface.co/api/models?limit=2"` y busca la cabecera `link`:
   así funciona la paginación que implementa `fetch_models`.
3. Crea tu proyecto en Neon, lanza la ingesta dos días distintos y abre `03_tendencias.ipynb`.
4. Mira en la pestaña **Actions** del repo qué plantillas sugiere GitHub para Python.
