"""Median annual compensation by survey year and work arrangement."""

import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.ticker import FuncFormatter, MaxNLocator

from ..data import COMPENSATION_COLUMN, WORK_ARRANGEMENTS
from . import ChartContext

COLORS = ("#42679f", "#147e78", "#9a6438")


def render(ax: Axes, cohort: pd.DataFrame, context: ChartContext) -> None:
    """Plot medians for groups that meet the valid-pay sample minimum."""
    ax.clear()
    start, end = context.year_range
    years = list(range(start, end + 1))
    pay = pd.to_numeric(cohort[COMPENSATION_COLUMN], errors="coerce").astype(float)
    valid = np.isfinite(pay) & pay.gt(0) & cohort["work_arrangement"].isin(WORK_ARRANGEMENTS)
    summary = (
        cohort.loc[valid, ["year", "work_arrangement"]]
        .assign(pay=pay.loc[valid])
        .groupby(["year", "work_arrangement"], observed=True)["pay"]
        .agg(n="size", median="median")
        .reindex(pd.MultiIndex.from_product(
            [years, WORK_ARRANGEMENTS], names=["year", "work_arrangement"]
        ))
    )
    medians = summary["median"].where(summary["n"].ge(context.min_sample_size))
    has_medians = medians.notna().any()

    ax.set_title(f"Median annual pay ({context.compensation_units})", loc="left",
                 fontsize=10, pad=24 if has_medians else 6)
    ax.set_xticks(years)
    ax.set_xlim(start - 0.25, max(start, end) + 0.25)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="x", length=0, pad=9, labelsize=9)
    ax.tick_params(axis="y", labelsize=9)
    if not has_medians:
        message = ("No valid compensation responses" if summary["n"].isna().all()
                   else f"No group meets the minimum of {context.min_sample_size:,}")
        ax.text(0.5, 0.5, message, transform=ax.transAxes, ha="center", va="center",
                color="#405066")
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        return

    # Keep missing medians in the series so lines break across unavailable years.
    for arrangement, color, marker in zip(WORK_ARRANGEMENTS, COLORS, ("o", "s", "^")):
        values = medians.xs(arrangement, level="work_arrangement")
        ax.plot(years, values, marker=marker, color=color, label=arrangement)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}"))
    ax.grid(axis="y", color="#dbe2eb", linewidth=0.8)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=3, frameon=False, fontsize=8)
    ax.set_xlabel(f"Survey year · minimum {context.min_sample_size:,} valid responses per point",
                  fontsize=9)
