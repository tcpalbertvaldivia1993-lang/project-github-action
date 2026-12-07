"""Carga de snapshots (desde Neon o desde la muestra offline) y cálculo de KPIs.

Nota: el campo `downloads` de la API son las descargas de los **últimos 30 días**,
no un acumulado histórico.
"""

import json
from datetime import date
from pathlib import Path

import pandas as pd

from hub_insights.config import PROJECT_ROOT, get_settings
from hub_insights.transform import to_rows

SAMPLE_PATH = PROJECT_ROOT / "data" / "sample_models.json"
UNKNOWN = "(sin dato)"

SNAPSHOTS_QUERY = """
SELECT s.snapshot_date, s.model_id, s.rank, s.downloads, s.likes,
       m.author, m.pipeline_tag, m.library_name, m.created_at, m.last_modified
FROM model_snapshots s
JOIN models m USING (model_id)
ORDER BY s.snapshot_date, s.rank
"""


def load_sample(path: Path = SAMPLE_PATH) -> pd.DataFrame:
    """Lee la muestra versionada `{"snapshot_date": ..., "models": [...]}`."""
    payload = json.loads(path.read_text(encoding="utf-8"))
    model_rows, snapshot_rows = to_rows(
        payload["models"], date.fromisoformat(payload["snapshot_date"])
    )
    models = pd.DataFrame(model_rows)
    snapshots = pd.DataFrame(snapshot_rows)
    return snapshots.merge(models, on="model_id")


def load_snapshots(database_url: str | None = None, use_db: bool = True) -> pd.DataFrame:
    """Snapshots con los datos del modelo. Usa Neon si hay DATABASE_URL; si no, la muestra.

    `df.attrs["source"]` indica de dónde salieron los datos ("neon" o "sample").
    """
    url = database_url or (get_settings().database_url if use_db else None)
    if url:
        from hub_insights import db  # import diferido: sin DB no hace falta psycopg

        with db.connect(url) as conn:
            df = db.read_df(conn, SNAPSHOTS_QUERY)
        source = "neon"
    else:
        df = load_sample()
        source = "sample"
    df["snapshot_date"] = pd.to_datetime(df["snapshot_date"])
    for col in ("pipeline_tag", "library_name", "author"):
        df[col] = df[col].fillna(UNKNOWN)
    df.attrs["source"] = source
    return df


def latest(df: pd.DataFrame) -> pd.DataFrame:
    """Solo la foto más reciente."""
    return df[df["snapshot_date"] == df["snapshot_date"].max()].reset_index(drop=True)


def summary(df: pd.DataFrame) -> dict:
    snap = latest(df)
    return {
        "snapshot_date": snap["snapshot_date"].max().date().isoformat(),
        "snapshots": int(df["snapshot_date"].nunique()),
        "models": int(len(snap)),
        "authors": int(snap["author"].nunique()),
        "downloads_30d": int(snap["downloads"].sum()),
        "likes": int(snap["likes"].sum()),
    }


def top_models(df: pd.DataFrame, n: int = 10, by: str = "downloads") -> pd.DataFrame:
    cols = ["model_id", "pipeline_tag", "library_name", "downloads", "likes"]
    return latest(df).nlargest(n, by)[cols].reset_index(drop=True)


def aggregate_by(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Nº de modelos, descargas y likes agrupados por `column` (foto más reciente)."""
    return (
        latest(df)
        .groupby(column)
        .agg(models=("model_id", "count"), downloads=("downloads", "sum"), likes=("likes", "sum"))
        .sort_values("downloads", ascending=False)
    )


def engagement(df: pd.DataFrame, min_downloads: int = 10_000) -> pd.DataFrame:
    """Likes por cada 1.000 descargas: qué modelos «gustan» más de lo que se descargan."""
    snap = latest(df)
    snap = snap[snap["downloads"] >= min_downloads].copy()
    snap["likes_per_1k"] = (snap["likes"] / snap["downloads"] * 1000).round(3)
    cols = ["model_id", "downloads", "likes", "likes_per_1k"]
    return snap.sort_values("likes_per_1k", ascending=False)[cols].reset_index(drop=True)


def growth(df: pd.DataFrame) -> pd.DataFrame:
    """Cambios entre las dos fotos más recientes. Vacío si solo hay una foto."""
    dates = sorted(df["snapshot_date"].unique())
    if len(dates) < 2:
        return pd.DataFrame(columns=["model_id", "downloads_delta", "likes_delta", "rank_change"])
    prev = df[df["snapshot_date"] == dates[-2]].set_index("model_id")
    curr = df[df["snapshot_date"] == dates[-1]].set_index("model_id")
    common = curr.index.intersection(prev.index)
    out = pd.DataFrame(
        {
            "downloads_delta": curr.loc[common, "downloads"] - prev.loc[common, "downloads"],
            "likes_delta": curr.loc[common, "likes"] - prev.loc[common, "likes"],
            # positivo = sube en el ranking
            "rank_change": prev.loc[common, "rank"] - curr.loc[common, "rank"],
        }
    )
    return out.sort_values("likes_delta", ascending=False).reset_index()
