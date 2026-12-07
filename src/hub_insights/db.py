"""Acceso a Postgres (Neon) con psycopg 3."""

from collections.abc import Iterable
from dataclasses import asdict

import pandas as pd
import psycopg

from hub_insights.config import PROJECT_ROOT
from hub_insights.transform import ModelRow, SnapshotRow

SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"

UPSERT_MODEL = """
INSERT INTO models (model_id, author, pipeline_tag, library_name, created_at, last_modified)
VALUES (%(model_id)s, %(author)s, %(pipeline_tag)s, %(library_name)s,
        %(created_at)s, %(last_modified)s)
ON CONFLICT (model_id) DO UPDATE SET
    author        = EXCLUDED.author,
    pipeline_tag  = EXCLUDED.pipeline_tag,
    library_name  = EXCLUDED.library_name,
    created_at    = EXCLUDED.created_at,
    last_modified = EXCLUDED.last_modified,
    updated_at    = now()
"""

UPSERT_SNAPSHOT = """
INSERT INTO model_snapshots (snapshot_date, model_id, rank, downloads, likes)
VALUES (%(snapshot_date)s, %(model_id)s, %(rank)s, %(downloads)s, %(likes)s)
ON CONFLICT (snapshot_date, model_id) DO UPDATE SET
    rank      = EXCLUDED.rank,
    downloads = EXCLUDED.downloads,
    likes     = EXCLUDED.likes
"""


def connect(database_url: str) -> psycopg.Connection:
    return psycopg.connect(database_url, connect_timeout=15)


def apply_schema(conn: psycopg.Connection) -> None:
    conn.execute(SCHEMA_PATH.read_text(encoding="utf-8"))


def upsert_models(conn: psycopg.Connection, rows: Iterable[ModelRow]) -> None:
    with conn.cursor() as cur:
        cur.executemany(UPSERT_MODEL, [asdict(r) for r in rows])


def upsert_snapshots(conn: psycopg.Connection, rows: Iterable[SnapshotRow]) -> None:
    with conn.cursor() as cur:
        cur.executemany(UPSERT_SNAPSHOT, [asdict(r) for r in rows])


def start_run(conn: psycopg.Connection, triggered_by: str) -> int:
    row = conn.execute(
        "INSERT INTO ingestion_runs (started_at, status, triggered_by) "
        "VALUES (now(), 'running', %s) RETURNING id",
        (triggered_by,),
    ).fetchone()
    return row[0]


def finish_run(
    conn: psycopg.Connection,
    run_id: int,
    status: str,
    models_count: int | None,
    error: str | None = None,
) -> None:
    conn.execute(
        "UPDATE ingestion_runs SET finished_at = now(), status = %s, models_count = %s, "
        "error = %s WHERE id = %s",
        (status, models_count, error, run_id),
    )


def read_df(conn: psycopg.Connection, query: str, params: tuple | None = None) -> pd.DataFrame:
    with conn.cursor() as cur:
        cur.execute(query, params)
        columns = [col.name for col in cur.description]
        return pd.DataFrame(cur.fetchall(), columns=columns)
