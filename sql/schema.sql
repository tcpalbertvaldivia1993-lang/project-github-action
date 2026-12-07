-- Esquema de hub_insights. Idempotente: se puede ejecutar tantas veces como se quiera.

CREATE TABLE IF NOT EXISTS models (
    model_id       TEXT PRIMARY KEY,
    author         TEXT,
    pipeline_tag   TEXT,
    library_name   TEXT,
    created_at     TIMESTAMPTZ,
    last_modified  TIMESTAMPTZ,
    first_seen_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Una "foto" diaria por modelo: permite medir el crecimiento de descargas y likes.
CREATE TABLE IF NOT EXISTS model_snapshots (
    snapshot_date  DATE    NOT NULL,
    model_id       TEXT    NOT NULL REFERENCES models (model_id) ON DELETE CASCADE,
    rank           INTEGER NOT NULL,
    downloads      BIGINT  NOT NULL,
    likes          INTEGER NOT NULL,
    PRIMARY KEY (snapshot_date, model_id)
);

CREATE TABLE IF NOT EXISTS ingestion_runs (
    id            SERIAL PRIMARY KEY,
    started_at    TIMESTAMPTZ NOT NULL,
    finished_at   TIMESTAMPTZ,
    models_count  INTEGER,
    status        TEXT NOT NULL,          -- success | failed
    triggered_by  TEXT NOT NULL,          -- local | github-actions
    error         TEXT
);

CREATE INDEX IF NOT EXISTS idx_snapshots_model ON model_snapshots (model_id);
