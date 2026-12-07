"""Tests de integración contra un Postgres real (Neon o local).

Se saltan si no hay TEST_DATABASE_URL. Usa una base de datos desechable: estos tests
crean y borran tablas.
"""

import os
from datetime import date

import pytest

from hub_insights.transform import to_rows

pytestmark = pytest.mark.integration

TEST_URL = os.getenv("TEST_DATABASE_URL")


@pytest.fixture
def conn():
    if not TEST_URL:
        pytest.skip("TEST_DATABASE_URL no definida")
    from hub_insights import db

    with db.connect(TEST_URL) as c:
        c.execute("DROP TABLE IF EXISTS model_snapshots, models, ingestion_runs")
        db.apply_schema(c)
        yield c
        c.rollback()


def test_upserts_are_idempotent(conn, page1):
    from hub_insights import db

    models, snapshots = to_rows(page1, date(2026, 12, 7))
    for _ in range(2):  # ejecutar dos veces el mismo día no duplica filas
        db.upsert_models(conn, models)
        db.upsert_snapshots(conn, snapshots)
    assert conn.execute("SELECT count(*) FROM models").fetchone()[0] == len(page1)
    assert conn.execute("SELECT count(*) FROM model_snapshots").fetchone()[0] == len(page1)

    run_id = db.start_run(conn, "test")
    db.finish_run(conn, run_id, "success", len(models))
    df = db.read_df(conn, "SELECT status, models_count FROM ingestion_runs")
    assert df.to_dict("records") == [{"status": "success", "models_count": len(page1)}]
