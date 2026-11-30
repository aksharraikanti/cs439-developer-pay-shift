"""Single-year distributions of annual total compensation by work arrangement."""

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.ticker import FuncFormatter, LogLocator, MaxNLocator, NullFormatter

from ..data import COMPENSATION_COLUMN, WORK_ARRANGEMENTS
from . import ChartContext

COLORS = ("#42679f", "#147e78", "#9a6438")


def render(ax: Axes, cohort: pd.DataFrame, context: ChartContext) -> None:
    ax.clear()
    ax.set_ylabel(f"Annual total compensation ({context.compensation_units})")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)

    year = context.details_year
    if year is None:
        ax.set_axis_off()
        ax.text(0.5, 0.5, "No supported survey year in the selected range.",
                transform=ax.transAxes, ha="center", va="center")
        return

    rows = cohort.loc[cohort["year"].eq(year)]
    pay = pd.to_numeric(rows[COMPENSATION_COLUMN], errors="coerce").astype(float)
    usable = np.isfinite(pay) & pay.gt(0)
    labels = []
    plotted = []
    positions = []
    colors = []
    minimum = context.min_sample_size
    for position, (arrangement, color) in enumerate(zip(WORK_ARRANGEMENTS, COLORS), start=1):
        values = pay.loc[usable & rows["work_arrangement"].eq(arrangement)].to_numpy()
        count = len(values)
        label = f"{arrangement}\nn = {count:,}"
        if count == 0:
            label += "\nNo usable pay"
        elif count < minimum:
            label += f"\nBelow minimum ({minimum:,})"
        else:
            plotted.append(values)
            positions.append(position)
            colors.append(color)
        labels.append(label)

    if plotted:
        artists = ax.boxplot(
            plotted, positions=positions, widths=0.45, manage_ticks=False,
            patch_artist=True, whis=1.5, showfliers=True,
            medianprops={"color": "white", "linewidth": 2},
            flierprops={"marker": ".", "markersize": 4, "markeredgecolor": "#566376"},
            whiskerprops={"color": "#566376"}, capprops={"color": "#566376"},
        )
        for box, color in zip(artists["boxes"], colors):
            box.set(facecolor=color, edgecolor=color)
        # Box/whisker statistics are calculated in dollars before scaling the axis.
        ax.set_yscale("log")
        ax.set_ylabel(f"Annual pay ({context.compensation_units}) · log scale")
        low, high = ax.get_ylim()
        if high / low < 3:
            ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        else:
            steps = (1, 2, 5) if high / low < 100 else (1,)
            ax.yaxis.set_major_locator(LogLocator(base=10, subs=steps, numticks=12))
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}" if value >= 1 else f"{value:g}"))
        ax.grid(axis="y", color="#dbe2eb", linewidth=0.8)
    else:
        message = ("No matching survey responses." if rows.empty
                   else "No work arrangement meets the sample minimum.")
        ax.text(0.5, 0.5, message, transform=ax.transAxes, ha="center", va="center",
                color="#405066")
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)

    ax.set_xticks(range(1, len(WORK_ARRANGEMENTS) + 1), labels)
    ax.tick_params(axis="x", length=0, pad=9, labelsize=9)
    ax.tick_params(axis="y", labelsize=9)
    ax.set_xlim(0.4, len(WORK_ARRANGEMENTS) + 0.6)
