# Capítulo 1 · The Basics

## Conceptos del libro

- **¿Qué es GitHub Actions?** Es dos cosas a la vez:
  - una **plataforma de automatización** que reacciona a *eventos* del repositorio
    (push, pull request, issues, un horario, una llamada manual…) ejecutando *workflows*;
  - un **framework** con piezas reutilizables (*actions*) y un formato declarativo (YAML).
- **Casos de uso:** CI/CD (compilar, probar y desplegar), pero también automatizar el
  propio repositorio (etiquetar issues, generar informes o publicar documentación).
- **Starter workflows:** plantillas que GitHub sugiere según el lenguaje del repo
  (las usaremos en el cap. 4).
- **Actions Marketplace:** catálogo público de actions que se pueden reutilizar
  (cap. 3).
- **Costes:**
  - *Modelo gratuito:* los repositorios **públicos** usan los runners estándar alojados
    en GitHub gratis y sin límite. Por eso este repo es público.
  - *Modelo de pago:* los repos privados tienen una cuota de minutos y de almacenamiento
    según el plan. Linux consume 1×, Windows 2× y macOS 10× (multiplicadores
    históricos; consulta la página actual de facturación de GitHub). Los artifacts y las
    cachés consumen almacenamiento.
- **¿Cuándo tiene sentido pasarse a Actions?** Cuando ya se invierte en GitHub, se
  quieren aprovechar las actions públicas, crear actions propias y gestionar artifacts
  y automatización en el mismo lugar que el código.

## Qué se aplicó en el proyecto

Antes de automatizar algo hace falta algo que automatizar. En este capítulo se creó
el "producto":

| Pieza | Para qué servirá en los próximos capítulos |
|---|---|
| `src/sales_analysis/` | Código que los workflows probarán (cap. 2–4) |
| `tests/` | Tests que el CI ejecutará en cada push y PR (cap. 4) |
| `notebooks/` | Se ejecutarán en CI con `nbmake`/`papermill` y se publicarán como artifacts (cap. 4, 7) |
| `data/sales.csv` | Dataset versionado para que los workflows no dependan de la red |
| `pyproject.toml` | Única fuente de dependencias: la usarán `setup-python` y la caché (cap. 7) |

Los notebooks contienen `assert` sobre la calidad de los datos: si los datos se rompen,
el notebook falla y, en el futuro, también el workflow.

## Cómo comprobarlo

En local:

```bash
pip install -e ".[dev]"
pytest
pytest --nbmake notebooks/
ruff check .
```

En GitHub: el repositorio existe y la pestaña **Actions** está vacía. GitHub ya sugiere
*starter workflows* para Python. No crees ninguno todavía: el primer workflow llega en el
capítulo 2.

## Ejercicios propuestos

1. Abre la pestaña **Actions** del repo y fíjate en las plantillas que propone GitHub.
2. Busca en el Marketplace (<https://github.com/marketplace?type=actions>) las actions
   `actions/checkout` y `actions/setup-python`: las usaremos pronto.
3. Revisa en *Settings → Billing* de tu cuenta cuántos minutos incluye tu plan para repos privados.
