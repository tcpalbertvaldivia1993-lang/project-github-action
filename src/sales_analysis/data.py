"""Carga y limpieza de datos."""

from pathlib import Path

import pandas as pd

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "data" / "sales.csv"
REQUIRED_COLUMNS = {"date", "region", "product", "units", "unit_price"}


def load_sales(path: str | Path = DEFAULT_PATH) -> pd.DataFrame:
    """Lee el CSV de ventas, valida columnas y añade la columna `revenue`."""
    df = pd.read_csv(path, parse_dates=["date"])
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas: {sorted(missing)}")
    df = df.dropna(subset=list(REQUIRED_COLUMNS))
    df = df[df["units"] > 0]
    df["revenue"] = df["units"] * df["unit_price"]
    return df.reset_index(drop=True)
