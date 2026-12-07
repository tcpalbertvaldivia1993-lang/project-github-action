"""Genera el dataset sintético data/sales.csv con una semilla fija.

Uso: python scripts/generate_data.py
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
START = date(2024, 1, 1)
DAYS = 365
REGIONS = ["Norte", "Sur", "Este", "Oeste"]
PRODUCTS = {"Portátil": 950.0, "Monitor": 210.0, "Teclado": 45.0, "Ratón": 25.0}

OUT = Path(__file__).resolve().parent.parent / "data" / "sales.csv"


def main() -> None:
    rng = random.Random(SEED)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "region", "product", "units", "unit_price"])
        for offset in range(DAYS):
            day = START + timedelta(days=offset)
            for _ in range(rng.randint(2, 6)):
                product = rng.choice(list(PRODUCTS))
                price = round(PRODUCTS[product] * rng.uniform(0.9, 1.1), 2)
                writer.writerow(
                    [day.isoformat(), rng.choice(REGIONS), product, rng.randint(1, 10), price]
                )
    print(f"Escrito {OUT}")


if __name__ == "__main__":
    main()
