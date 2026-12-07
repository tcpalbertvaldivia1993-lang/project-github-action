"""Funciones reutilizables para analizar el dataset de ventas."""

from sales_analysis.data import load_sales
from sales_analysis.metrics import monthly_revenue, revenue_by, summary_kpis

__all__ = ["load_sales", "monthly_revenue", "revenue_by", "summary_kpis"]
