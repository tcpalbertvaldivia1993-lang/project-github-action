import pandas as pd
import pytest


@pytest.fixture
def sample_csv(tmp_path):
    path = tmp_path / "sales.csv"
    pd.DataFrame(
        {
            "date": ["2024-01-01", "2024-01-15", "2024-02-01", "2024-02-02"],
            "region": ["Norte", "Sur", "Norte", "Este"],
            "product": ["Ratón", "Monitor", "Ratón", "Teclado"],
            "units": [2, 1, 0, 4],
            "unit_price": [25.0, 200.0, 25.0, 60.0],
        }
    ).to_csv(path, index=False)
    return path
