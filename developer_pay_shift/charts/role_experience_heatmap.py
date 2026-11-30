"""Median compensation by role and experience for the selected year range.

Uses the team's prepared categories and compensation field; no raw-data mapping
or inflation conversion happens in this renderer. Shared filtering is supplied
by the shell. Each cell's N counts only usable compensation responses.
"""

from textwrap import fill

import numpy as np
import pandas as pd
from matplotlib import colormaps
from matplotlib.axes import Axes
from matplotlib.ticker import FuncFormatter

from ..data import COMPENSATION_COLUMN

EXPERIENCE_BANDS = ("0–2", "3–5", "6–10", "11–15", "16+")


def render(ax: Axes, cohort: pd.DataFrame, context) -> None:
    """Draw into the supplied axes without modifying the cohort.

    Context follows the README contract: year_range, min_sample_size and
    compensation_units. Multiple selected years are pooled before aggregation.
    """
    ax.clear()
    ax.set_axis_on()
    start, end = context.year_range
    ax.set_title(f"Median compensation · {start}–{end}", fontsize=10)
    ax.set_xlabel("Professional work experience (years)")

    rows = cohort.loc[cohort["year"].between(start, end)]
    roles = rows["role"].astype("string").str.strip()
    valid_role = roles.notna() & roles.ne("")
    role_order = sorted(roles.loc[valid_role].unique())
    if not role_order:
        ax.set_axis_off()
        ax.text(.5, .5, "No matching roles in the selected range.",
                transform=ax.transAxes, ha="center", va="center")
        return

    pay = pd.to_numeric(rows[COMPENSATION_COLUMN], errors="coerce").astype(float)
    usable = valid_role & rows["experience_band"].isin(EXPERIENCE_BANDS) & np.isfinite(pay) & pay.gt(0)
    values = pd.DataFrame({
        "role": roles.loc[usable],
        "experience_band": rows.loc[usable, "experience_band"],
        "pay": pay.loc[usable],
    })
    cells = values.groupby(["role", "experience_band"], observed=True)["pay"].agg(["count", "median"])
    index = pd.MultiIndex.from_product([role_order, EXPERIENCE_BANDS], names=["role", "experience_band"])
    cells = cells.reindex(index)
    counts = cells["count"].fillna(0).to_numpy().reshape(-1, len(EXPERIENCE_BANDS))
    medians = cells["median"].to_numpy().reshape(counts.shape)
    masked_cells = (counts < context.min_sample_size) | ~np.isfinite(medians)
    shown = np.ma.masked_where(masked_cells, medians)
    # Copy the colormap so unavailable-cell styling does not change other charts.
    cmap = colormaps["viridis"].copy()
    cmap.set_bad("#e5e7eb")
    image = ax.imshow(shown, cmap=cmap, aspect="auto")
    if shown.count():
        # Inset axes are cleared with the parent on redraw, preventing colorbar buildup.
        colorbar = ax.figure.colorbar(image, cax=ax.inset_axes([0, -0.17, 1, .025]), orientation="horizontal")
        colorbar.ax.tick_params(labelsize=8)
        colorbar.set_label(context.compensation_units, fontsize=9)
        colorbar.ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"${value / 1000:,.1f}k"))

    for row in range(len(role_order)):
        for column in range(len(EXPERIENCE_BANDS)):
            count = int(counts[row, column])
            if count == 0:
                label = "No usable pay\nn = 0"
            elif masked_cells[row, column]:
                label = f"Below minimum\nn = {count:,}"
            else:
                label = f"${medians[row, column] / 1000:,.0f}k\nn = {count:,}"
            ax.text(column, row, label, ha="center", va="center", fontsize=8,
                    bbox={"facecolor": "white", "edgecolor": "none", "alpha": .85, "pad": 2})
    ax.set_xticks(range(len(EXPERIENCE_BANDS)), EXPERIENCE_BANDS)
    ax.set_yticks(range(len(role_order)), [fill(role, width=16) for role in role_order])
    ax.tick_params(axis="both", length=0, labelsize=9)
    if not shown.count():
        ax.set_title(f"Median compensation · {start}–{end}\nNo cell meets the sample minimum.", fontsize=10)
