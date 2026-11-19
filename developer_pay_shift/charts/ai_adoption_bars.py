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
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0,100)
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=100))

    if context.details_year is None:
        ax.set_axis_off()
        ax.text(0.5, 0.5, "No supported survey year in the selected range.",
                transform=ax.transAxes, ha="center", va="center")
        return

    year = context.details_year
    rows = cohort.loc[cohort["year"].eq(year)] 

    using_percents = []
    planning_percents = []
    no_plans_percents = []
    labels = []
    minimum = context.min_sample_size
    has_plotted_bars = False

    for arrangement in WORK_ARRANGEMENTS:
        group = rows.loc[rows["work_arrangement"].eq(arrangement)]
        using = (group["ai_adoption"] == "Using").sum()
        planning = (group["ai_adoption"] == "Planning").sum()
        no_plans = (group["ai_adoption"] == "No plans").sum()
        total = using + planning + no_plans

        label = arrangement + "\nn = " + str(total)
        if total == 0:
            label = label + "\nNo AI responses"
            using_percents.append(0.0)
            planning_percents.append(0.0)
            no_plans_percents.append(0.0)
        elif total < minimum:
            label = label + "\nBelow minimum (" + str(minimum) + ")"
            using_percents.append(0.0)
            planning_percents.append(0.0)
            no_plans_percents.append(0.0)
        else:
            has_plotted_bars = True
            using_percents.append(using / total * 100)
            planning_percents.append(planning / total * 100)
            no_plans_percents.append(no_plans / total * 100)
        
        labels.append(label)

    left_offset = np.zeros(len(WORK_ARRANGEMENTS))
    layers = [("Using", using_percents, COLORS[0]), ("Planning", planning_percents, COLORS[1]), ("No plans", no_plans_percents, COLORS[2])]

    if not has_plotted_bars:
        ax.set_axis_off()
        ax.text(0.5,0.5, "No work arrangement meets the sample minimum.", transform = ax.transAxes, ha="center", va="center")
        return
    
    for category, percents, color in layers:
        bars = ax.barh(labels, percents, left=left_offset, color=color, label = category, height=0.5)
        ax.bar_label(bars, fmt=lambda v: f"{v:.0f}%" if v >= 8 else "", label_type="center", color="white", fontweight="bold", fontsize=10)
        left_offset += np.array(percents)

    ax.invert_yaxis()
    ax.grid(axis="x", color = "#d8dee9", linewidth=0.8)
    ax.set_title(f"AI adoption · {year}", pad=25)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.1), ncol=3, frameon=False)
