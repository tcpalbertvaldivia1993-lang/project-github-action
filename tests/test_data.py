import pandas as pd
import pytest

from sales_analysis import load_sales


def test_load_sales_adds_revenue_and_drops_zero_units(sample_csv):
    df = load_sales(sample_csv)
    assert len(df) == 3  # la fila con 0 unidades se descarta
    assert df["revenue"].tolist() == [50.0, 200.0, 240.0]


def test_load_sales_rejects_missing_columns(tmp_path):
    path = tmp_path / "bad.csv"
    pd.DataFrame({"date": ["2024-01-01"], "units": [1]}).to_csv(path, index=False)
    with pytest.raises(ValueError, match="Faltan columnas"):
        load_sales(path)


def test_default_dataset_loads():
    df = load_sales()
    assert not df.empty
