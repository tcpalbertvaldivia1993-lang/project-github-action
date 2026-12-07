"""Cliente mínimo de la API REST del Hub de Hugging Face.

Documentación: https://huggingface.co/docs/hub/api
"""

import logging
import time

import requests

API_URL = "https://huggingface.co/api/models"
EXPAND_FIELDS = (
    "author",
    "downloads",
    "likes",
    "pipeline_tag",
    "library_name",
    "createdAt",
    "lastModified",
)
RETRY_STATUS = {429, 500, 502, 503, 504}

log = logging.getLogger(__name__)


class HubAPIError(RuntimeError):
    """La API respondió con un error que no se resolvió tras los reintentos."""


def _get(
    session: requests.Session,
    url: str,
    params: list[tuple[str, str]] | None,
    max_retries: int,
    backoff: float,
    timeout: float,
) -> requests.Response:
    for attempt in range(max_retries + 1):
        resp = session.get(url, params=params, timeout=timeout)
        if resp.status_code not in RETRY_STATUS:
            if not resp.ok:
                raise HubAPIError(f"HTTP {resp.status_code} en {resp.url}: {resp.text[:200]}")
            return resp
        if attempt < max_retries:
            wait = float(resp.headers.get("Retry-After", backoff * 2**attempt))
            log.warning("HTTP %s, reintento %d en %.1fs", resp.status_code, attempt + 1, wait)
            time.sleep(wait)
    raise HubAPIError(f"HTTP {resp.status_code} tras {max_retries} reintentos: {resp.url}")


def fetch_models(
    limit: int = 500,
    sort: str = "downloads",
    token: str | None = None,
    page_size: int = 100,
    session: requests.Session | None = None,
    max_retries: int = 3,
    backoff: float = 1.0,
    timeout: float = 30.0,
) -> list[dict]:
    """Devuelve hasta `limit` modelos ordenados de mayor a menor por `sort`.

    La API pagina con la cabecera `Link: <...&cursor=...>; rel="next"`; la seguimos
    hasta reunir `limit` modelos o hasta que no haya más páginas.
    """
    if limit <= 0:
        return []
    session = session or requests.Session()
    session.headers["User-Agent"] = "hub-insights/0.2 (learning-github-actions)"
    if token:
        session.headers["Authorization"] = f"Bearer {token}"

    params: list[tuple[str, str]] | None = [
        ("sort", sort),
        ("direction", "-1"),
        ("limit", str(min(page_size, limit))),
        *(("expand[]", field) for field in EXPAND_FIELDS),
    ]
    url: str | None = API_URL
    models: list[dict] = []
    while url and len(models) < limit:
        resp = _get(session, url, params, max_retries, backoff, timeout)
        page = resp.json()
        if not page:
            break
        models.extend(page)
        url = resp.links.get("next", {}).get("url")
        params = None  # la URL "next" ya incluye todos los parámetros + el cursor
        log.info("Descargados %d modelos", len(models))
    return models[:limit]
