"""Cálculo de KPIs."""

import pandas as pd


def summary_kpis(df: pd.DataFrame) -> dict[str, float]:
    """KPIs globales: ingresos, unidades, nº de pedidos y ticket medio."""
    orders = len(df)
    revenue = float(df["revenue"].sum())
    return {
        "revenue": round(revenue, 2),
        "units": int(df["units"].sum()),
        "orders": orders,
        "avg_ticket": round(revenue / orders, 2) if orders else 0.0,
    }


def revenue_by(df: pd.DataFrame, column: str) -> pd.Series:
    """Ingresos agrupados por una columna, ordenados de mayor a menor."""
    return df.groupby(column)["revenue"].sum().sort_values(ascending=False)


def monthly_revenue(df: pd.DataFrame) -> pd.Series:
    """Ingresos por mes (índice: periodo mensual)."""
    return df.groupby(df["date"].dt.to_period("M"))["revenue"].sum()
