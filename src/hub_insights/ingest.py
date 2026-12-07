"""Pipeline de ingesta: API de Hugging Face -> transformación -> Neon.

Uso:
    python -m hub_insights.ingest                 # usa HF_LIMIT y DATABASE_URL de .env
    python -m hub_insights.ingest --limit 50 --dry-run
"""

import argparse
import json
import logging
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

from hub_insights import db
from hub_insights.config import PROJECT_ROOT, Settings, get_settings
from hub_insights.hf_client import fetch_models
from hub_insights.transform import to_rows

DEFAULT_OUTPUT = PROJECT_ROOT / "output" / "models.json"

log = logging.getLogger("hub_insights.ingest")


def _save_raw(models: list[dict], output: Path | None) -> None:
    if output is None:
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(models, indent=1, ensure_ascii=False), encoding="utf-8")
    log.info("JSON bruto guardado en %s", output)


def _triggered_by() -> str:
    # GitHub Actions define GITHUB_ACTIONS=true en todos los runners (cap. 6)
    return "github-actions" if os.getenv("GITHUB_ACTIONS") == "true" else "local"


def run(
    settings: Settings,
    limit: int,
    dry_run: bool = False,
    output: Path | None = DEFAULT_OUTPUT,
) -> int:
    """Ejecuta la ingesta y devuelve el número de modelos procesados."""
    today = datetime.now(UTC).date()

    if dry_run:
        models = fetch_models(limit=limit, token=settings.hf_token)
        _save_raw(models, output)
        model_rows, _ = to_rows(models, today)
        log.info(
            "[dry-run] %d modelos descargados; no se escribe en la base de datos", len(model_rows)
        )
        return len(model_rows)

    if not settings.database_url:
        raise SystemExit("Falta DATABASE_URL (ver .env.example y docs/neon.md) o usa --dry-run")

    with db.connect(settings.database_url) as conn:
        db.apply_schema(conn)
        run_id = db.start_run(conn, _triggered_by())
        conn.commit()
        try:
            models = fetch_models(limit=limit, token=settings.hf_token)
            _save_raw(models, output)
            model_rows, snapshot_rows = to_rows(models, today)
            db.upsert_models(conn, model_rows)
            db.upsert_snapshots(conn, snapshot_rows)
            db.finish_run(conn, run_id, "success", len(model_rows))
            conn.commit()
        except Exception as exc:
            conn.rollback()
            db.finish_run(conn, run_id, "failed", None, str(exc)[:500])
            conn.commit()
            raise
    log.info("Ingesta %d completada: %d modelos (snapshot %s)", run_id, len(model_rows), today)
    return len(model_rows)


def main(argv: list[str] | None = None) -> int:
    settings = get_settings()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--limit", type=int, default=settings.hf_limit)
    parser.add_argument("--dry-run", action="store_true", help="no escribe en la base de datos")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="JSON bruto")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    count = run(settings, limit=args.limit, dry_run=args.dry_run, output=args.output)
    print(f"models_count={count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
