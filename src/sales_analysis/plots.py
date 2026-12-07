"""Gráficos reutilizables."""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes


def plot_bar(series: pd.Series, title: str, ylabel: str = "Ingresos (€)") -> Axes:
    """Gráfico de barras simple a partir de una Series."""
    _, ax = plt.subplots(figsize=(8, 4))
    series.plot.bar(ax=ax)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("")
    plt.tight_layout()
    return ax
