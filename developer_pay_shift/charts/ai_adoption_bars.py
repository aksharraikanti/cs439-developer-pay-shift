"""Single-year AI adoption shares by work arrangement."""

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.ticker import PercentFormatter

from ..data import WORK_ARRANGEMENTS
from . import ChartContext

COLORS = ("#42679f", "#147e78", "#9a6438")
AI_CATEGORIES = ("Using", "Planning", "No plans")


def render(ax: Axes, cohort: pd.DataFrame, context: ChartContext) -> None:
    ax.clear()
    year = context.details_year
    if year is None:
        ax.set_axis_off()
        ax.text(0.5, 0.5, "No supported survey year in the selected range.",
                transform=ax.transAxes, ha="center", va="center")
        return

    rows = cohort.loc[cohort["year"].eq(year)]
    labels = []
    shares = []
    minimum = context.min_sample_size
    for arrangement in WORK_ARRANGEMENTS:
        answers = rows.loc[rows["work_arrangement"].eq(arrangement), "ai_adoption"]
        counts = answers.value_counts().reindex(AI_CATEGORIES, fill_value=0).to_numpy()
        total = int(counts.sum())
        label = f"{arrangement}\nn = {total:,}"
        if total == 0:
            label += "\nNo AI responses"
        elif total < minimum:
            label += f"\nBelow minimum ({minimum:,})"
        labels.append(label)
        shares.append(counts / total * 100 if total >= minimum else np.zeros(len(AI_CATEGORIES)))

    positions = np.arange(len(WORK_ARRANGEMENTS))
    ax.set_axis_on()
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, 100)
    ax.set_yticks(positions, labels)
    ax.set_ylim(len(positions) - 0.5, -0.5)

    if not np.any(shares):
        ax.set_xticks([])
        ax.set_title(f"AI adoption · {year}")
        ax.text(0.5, 0.5, "No work arrangement meets the sample minimum.",
                transform=ax.transAxes, ha="center", va="center", wrap=True)
        return

    offsets = np.zeros(len(positions))
    for category, color, percentages in zip(AI_CATEGORIES, COLORS, np.transpose(shares)):
        bars = ax.barh(positions, percentages, left=offsets, color=color, label=category, height=0.5)
        ax.bar_label(bars, fmt=lambda value: f"{value:.0f}%" if value >= 8 else "",
                     label_type="center", color="white", fontweight="bold", fontsize=10)
        offsets += percentages

    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100))
    ax.grid(axis="x", color="#d8dee9", linewidth=0.8)
    ax.set_title(f"AI adoption · {year}", pad=25)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.1), ncol=3, frameon=False)
