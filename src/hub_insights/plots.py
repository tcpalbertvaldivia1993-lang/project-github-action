"""Gráficos reutilizables."""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes


def barh(series: pd.Series, title: str, xlabel: str = "") -> Axes:
    """Barras horizontales con el valor mayor arriba."""
    _, ax = plt.subplots(figsize=(8, max(3, 0.35 * len(series))))
    series.sort_values().plot.barh(ax=ax)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("")
    plt.tight_layout()
    return ax
