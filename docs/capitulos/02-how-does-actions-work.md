# Capítulo 2 · How Does Actions Work?

## Conceptos del libro

**El flujo general:**
1. Ocurre un **evento** en el repositorio. Normalmente lleva asociado un SHA1 y una *ref*
   (p. ej. una rama), aunque no siempre: un comentario en un issue, por ejemplo, no la tiene.
2. GitHub busca en **`.github/workflows/`** los archivos YAML (`.yml` o `.yaml`) que responden a ese evento.
3. Lanza una **ejecución (run)** de cada workflow que coincide.

**Los componentes:**

| Componente | Qué es | Clave YAML |
|---|---|---|
| Evento | Lo que dispara el workflow | `on` |
| Workflow | El "pipeline": eventos + jobs | el archivo entero |
| Job | Grupo de steps con un objetivo; **se ejecuta en un runner** | `jobs.<id>` |
| Runner | Máquina (física, virtual o contenedor) donde corre el job | `runs-on` |
| Step | Unidad básica: invoca una action **o** ejecuta un comando | `steps` |
| Action | Pieza reutilizable predefinida | `uses` (+ `with` para los parámetros) |
| Comando | Línea de shell en el runner | `run` |

**Reglas clave:**
- Los **jobs** se ejecutan **en paralelo** por defecto, cada uno en su propio runner.
- Los **steps** de un job se ejecutan **en orden**, en el mismo runner.
- El éxito o fracaso se muestra **por job**: cuantos más jobs, más detalle a primera vista.
- Algunos eventos (como `schedule`) solo funcionan si el workflow está en la **rama por defecto**.

**Erratas del libro** (cuidado al copiar los ejemplos):
- `scheduled:` → lo correcto es **`schedule:`**
- `workflow-dispatch` / `repository-dispatch` → **`workflow_dispatch`** / **`repository_dispatch`**

## Qué se aplicó en el proyecto

Archivo: [`.github/workflows/hola.yml`](../../.github/workflows/hola.yml)

```
  saludo ──┐
           ├──▶ tests
  api-hf ──┘
```

| Concepto | Dónde se ve en `hola.yml` |
|---|---|
| Tres tipos de evento | `push` (a `main` y `cap-*`), `pull_request` (contra `main`) y `workflow_dispatch` (manual) |
| Calificadores (filtros) | `branches:` en `push` y `pull_request` |
| Jobs en paralelo | `saludo` y `api-hf` no tienen `needs`: arrancan a la vez |
| Encadenar jobs | `tests` tiene `needs: [saludo, api-hf]`: espera a que terminen **con éxito** (el `needs` se amplía en el cap. 8) |
| Runner | `runs-on: ubuntu-latest` en cada job |
| Steps `run` | Saludo, datos del evento, info del runner y `curl` a la API de Hugging Face |
| Steps `uses` | `actions/checkout@v7` (sin parámetros) |
| Steps `uses` + `with` | `actions/setup-python@v7` con `python-version: '3.12'` |
| Steps secuenciales | En `tests`: checkout → Python → dependencias → pytest (cada uno depende del anterior) |

**Diferencias con el libro:**
- El libro usa `actions/checkout@v3` y `actions/setup-go@v2`. Aquí usamos las versiones mayores
  actuales (`@v7`). Lo que va tras `@` es la **versión** (un tag, una rama o un SHA). En el cap. 9 veremos
  por qué conviene fijar un SHA.
- Los steps usan variables de entorno que GitHub define en todos los runners (`$GITHUB_EVENT_NAME`,
  `$GITHUB_SHA`, `$RUNNER_OS`…). Se estudian a fondo en el cap. 6.

**¿Por qué un job `api-hf`?** Demuestra que el runner tiene acceso a Internet y puede llamar a la
misma API que usa nuestro pipeline. La ingesta real hacia Neon llegará cuando tengamos *secrets* (cap. 6).

## Cómo comprobarlo

1. Pestaña **Actions** → workflow **Hola Actions (cap. 2)**.
2. En el run de un push verás **3 jobs**: `saludo` y `api-hf` empiezan a la vez, y `tests` espera a ambos.
   El grafo de la página del run muestra esa estructura.
3. Entra en `saludo` → step **¿Qué evento me ha disparado?** El evento será `push`.
4. En el PR del capítulo se disparan **dos** runs: uno por `push` (a la rama `cap-02-…`) y otro por
   `pull_request`. Compara el valor de `Evento` y de `Ref` en cada uno.
5. Lanza el workflow **a mano**: **Run workflow** (botón que aparece gracias a `workflow_dispatch`).
   El evento será `workflow_dispatch`.

Desde la terminal, con la CLI de GitHub:

```bash
gh run list --workflow hola.yml          # ejecuciones
gh run watch                             # seguir una ejecución en vivo
gh workflow run hola.yml --ref main      # disparo manual (workflow_dispatch)
gh run view --log --job <id>             # logs de un job
```

## Ejercicios propuestos

1. **Romper el encadenamiento:** quita el `needs` de `tests` en una rama y observa que los 3 jobs
   arrancan a la vez.
2. **Provocar un fallo:** cambia `pytest` por `pytest --fail-test` (opción inexistente). ¿Qué jobs
   aparecen en rojo? ¿A qué nivel se ve el fallo: job o step?
3. **Fallo en cadena:** haz que falle `api-hf` (p. ej. con `exit 1`). ¿Qué le pasa a `tests`?
   (Pista: aparece como *skipped*.)
4. **Filtro de rutas:** añade `paths: ['src/**', 'tests/**']` bajo `push` y comprueba que un cambio
   solo en `docs/` ya no dispara el workflow.
