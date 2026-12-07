from sales_analysis import load_sales, monthly_revenue, revenue_by, summary_kpis


def test_summary_kpis(sample_csv):
    kpis = summary_kpis(load_sales(sample_csv))
    assert kpis == {"revenue": 490.0, "units": 7, "orders": 3, "avg_ticket": 163.33}


def test_revenue_by_region_sorted(sample_csv):
    by_region = revenue_by(load_sales(sample_csv), "region")
    assert by_region.index.tolist() == ["Este", "Sur", "Norte"]


def test_monthly_revenue(sample_csv):
    monthly = monthly_revenue(load_sales(sample_csv))
    assert monthly.tolist() == [250.0, 240.0]
