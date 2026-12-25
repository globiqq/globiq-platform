"""Chart style: the validated default categorical palette (fixed slot order), recessive grid, thin marks.

Colors are assigned by *entity* (see ``color_for``) so a filtered chart never repaints surviving series.
Text always uses neutral ink, never the series color.
"""
from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt

SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
SEQ_BLUE = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]

# fixed entity -> slot assignment (never cycled, never rank-based)
ENTITY_SLOT = {"exact": 6, "exact_then_bm25": 6, "overlap": 3, "word_tfidf": 1, "bm25": 0, "char_tfidf": 1,
               "A": 3, "B": 0, "C": 1, "C_lite": 2, "product": 0, "listing": 1, "company": 2,
               "dev": 0, "test": 1, "en": 0, "ar": 1, "mixed": 2}


def color_for(entity: str) -> str:
    return SERIES[ENTITY_SLOT.get(entity, 7)]


def apply() -> None:
    mpl.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
        "text.color": INK, "axes.titlecolor": INK, "axes.titlesize": 11, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
        "axes.axisbelow": True, "axes.spines.top": False, "axes.spines.right": False,
        "font.size": 9, "legend.frameon": False, "figure.dpi": 110, "savefig.dpi": 130,
        "axes.prop_cycle": mpl.cycler(color=SERIES),
    })


def label_bars(ax, fmt="{:.2f}", horizontal=False, pad=3):
    """Direct value labels in neutral ink (selective use only: few bars)."""
    for bar in ax.patches:
        v = bar.get_width() if horizontal else bar.get_height()
        if v != v:
            continue
        if horizontal:
            ax.annotate(fmt.format(v), (v, bar.get_y() + bar.get_height() / 2), xytext=(pad, 0),
                        textcoords="offset points", va="center", fontsize=8, color=INK2)
        else:
            ax.annotate(fmt.format(v), (bar.get_x() + bar.get_width() / 2, v), xytext=(0, pad),
                        textcoords="offset points", ha="center", fontsize=8, color=INK2)


def save(fig, path):
    from pathlib import Path
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight")
