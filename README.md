# Learning GitHub Actions · Proyecto práctico con Python y Jupyter

Proyecto que evoluciona **capítulo a capítulo** del libro *Learning GitHub Actions*
(Brent Laster, O'Reilly). El "producto" es un pequeño análisis de datos de ventas
con notebooks de Jupyter. Los workflows de GitHub Actions lo van a probar,
ejecutar, analizar, asegurar y publicar a medida que avancen los capítulos.

## Estructura

```
src/sales_analysis/   Paquete Python reutilizable (carga de datos, KPIs, gráficos)
data/sales.csv        Dataset sintético (regenerable con scripts/generate_data.py)
notebooks/            Notebooks de análisis (exploración y KPIs)
tests/                Tests con pytest
docs/capitulos/       Guía de cada capítulo: conceptos → qué se aplicó → cómo probarlo
.github/workflows/    Workflows de GitHub Actions (crecen con cada capítulo)
```

## Uso en local

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

pytest                              # tests del paquete
pytest --nbmake notebooks/          # ejecuta los notebooks de principio a fin
ruff check . && ruff format --check .   # lint y formato (incluye .ipynb)
jupyter lab                         # abrir los notebooks
```

## Progreso por capítulos

Cada capítulo se desarrolla en una rama `cap-NN-*`, se integra en `main` mediante un PR
y se marca con el tag `cap-NN`. Para ver el proyecto tal como quedó en un capítulo:
`git checkout cap-NN`.

| Cap. | Tema | Qué se aplica | Estado |
|---|---|---|---|
| 1 | The Basics | Esqueleto del proyecto, repo en GitHub | ✅ [guía](docs/capitulos/01-the-basics.md) |
| 2 | How Does Actions Work? | Primer workflow: eventos, jobs, steps | ⏳ |
| 3 | What's in an Action? | Acciones del Marketplace, `with:`, versiones | ⏳ |
| 4 | Working with Workflows | CI de Python: lint, tests, notebooks | ⏳ |
| 5 | Runners | Runners alojados en GitHub y self-hosted (WSL) | ⏳ |
| 6 | Workflow Environments | Contextos, env, vars, secrets, permisos, environments | ⏳ |
| 7 | Managing Data | Inputs/outputs, artifacts, caché, papermill | ⏳ |
| 8 | Workflow Execution | Filtros, schedule, concurrencia, matrices, condicionales | ⏳ |
| 9 | Actions and Security | CODEOWNERS, Dependabot, CodeQL, pinning, inyección | ⏳ |
| 10 | Monitoring & Debugging | Badges, job summaries, logs, debug | ⏳ |
| 11 | Custom Actions | Acciones composite, Docker y JavaScript | ⏳ |
| 12 | Advanced Workflows | Workflows reutilizables y starter workflows | ⏳ |
| 13 | Advanced Techniques | gh CLI/API, matrices dinámicas, contenedores, servicios | ⏳ |
| 14 | Migrating | Jenkins / GitLab / CircleCI → Actions, Importer | ⏳ |
