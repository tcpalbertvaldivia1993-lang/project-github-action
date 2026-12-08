# Learning GitHub Actions · Proyecto práctico: Hugging Face → Neon → Jupyter

Proyecto que evoluciona **capítulo a capítulo** del libro *Learning GitHub Actions*
(Brent Laster, O'Reilly). El "producto" es un pipeline de datos real:

1. descarga los modelos más populares de la **[API del Hub de Hugging Face](https://huggingface.co/docs/hub/api)**;
2. los guarda como una foto diaria en una base de datos **Postgres en [Neon](https://neon.tech)**;
3. los analiza en **notebooks de Jupyter** (rankings, tareas, librerías y tendencias).

Los workflows de GitHub Actions lo van a probar, ejecutar a diario, asegurar y publicar
a medida que avancen los capítulos.

```
Hugging Face API ──▶ python -m hub_insights.ingest ──▶ Neon (Postgres) ──▶ notebooks/
```

## Estructura

```
src/hub_insights/     Paquete: cliente de la API, transformación, acceso a BD, ingesta, análisis
sql/schema.sql        Esquema (models, model_snapshots, ingestion_runs), idempotente
data/                 Muestra real de la API para trabajar sin base de datos
notebooks/            01_ingesta · 02_exploracion · 03_tendencias
tests/                Unitarios (HTTP simulado) + integración opcional con Postgres
docs/                 Guía de Neon y guía de cada capítulo
.github/workflows/    Workflows de GitHub Actions (crecen con cada capítulo)
```

## Uso en local

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

cp .env.example .env                # y pon tu DATABASE_URL de Neon (ver docs/neon.md)
python -m hub_insights.ingest       # API -> Neon   (--dry-run para no tocar la BD)

pytest                              # tests unitarios
pytest --nbmake notebooks/          # ejecuta los notebooks de principio a fin
ruff check . && ruff format --check .
jupyter lab
```

Sin `DATABASE_URL`, los notebooks usan la muestra `data/sample_models.json`.

## Progreso por capítulos

Cada capítulo se desarrolla en una rama `cap-NN-*`, se integra en `main` mediante un PR
y se marca con el tag `cap-NN`. Para ver el proyecto tal como quedó en un capítulo:
`git checkout cap-NN`.

| Cap. | Tema | Qué se aplica | Estado |
|---|---|---|---|
| 1 | The Basics | Pipeline HF API → Neon → notebooks, repo en GitHub | ✅ [guía](docs/capitulos/01-the-basics.md) |
| 2 | How Does Actions Work? | Primer workflow: eventos, jobs en paralelo y con `needs`, steps `uses`/`run` | ✅ [guía](docs/capitulos/02-how-does-actions-work.md) |
| 3 | What's in an Action? | Acciones del Marketplace, `with:`, versiones | ⏳ |
| 4 | Working with Workflows | CI de Python: lint, tests, notebooks | ⏳ |
| 5 | Runners | Runners alojados en GitHub y self-hosted (WSL) | ⏳ |
| 6 | Workflow Environments | Secrets de Neon/HF, vars, environments staging/production | ⏳ |
| 7 | Managing Data | Inputs/outputs, artifacts, caché, papermill | ⏳ |
| 8 | Workflow Execution | Ingesta diaria (schedule), concurrencia, matrices, condicionales | ⏳ |
| 9 | Actions and Security | CODEOWNERS, Dependabot, CodeQL, pinning, inyección | ⏳ |
| 10 | Monitoring & Debugging | Badges, job summaries, logs, debug | ⏳ |
| 11 | Custom Actions | Acciones composite, Docker y JavaScript | ⏳ |
| 12 | Advanced Workflows | Workflows reutilizables y starter workflows | ⏳ |
| 13 | Advanced Techniques | gh CLI/API, matrices dinámicas, Postgres como servicio, ramas de Neon por PR | ⏳ |
| 14 | Migrating | Jenkins / GitLab / CircleCI → Actions, Importer | ⏳ |
