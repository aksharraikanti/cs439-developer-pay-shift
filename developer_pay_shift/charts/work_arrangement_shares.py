"""Trends tab: share of Remote, Hybrid/Flexible and In Person respondents per year.

Owner: Wankyu.

Each year is one 100% horizontal bar. Only respondents with a work-arrangement
answer count toward that year's denominator, which is printed beside the bar.
Years below ``min_sample_size`` are drawn as an empty outline with a note instead
of percentages.
"""

from collections.abc import Mapping

import pandas as pd

from ..data import WORK_ARRANGEMENTS

TITLE = "Work arrangement by survey year"
# Categorical slots 1-3 of the validated reference palette (light mode).
COLORS = dict(zip(WORK_ARRANGEMENTS, ("#2a78d6", "#eb6834", "#1baf7a")))
TEXT_PRIMARY = "#0b0b0b"
TEXT_SECONDARY = "#52514e"
GRID = "#e3e2de"
MIN_LABEL_SHARE = 0.08  # segments narrower than this get no percentage label
DEFAULT_MIN_SAMPLE_SIZE = 50


def _context_value(context, name, default=None):
    if isinstance(context, Mapping):
        return context.get(name, default)
    return getattr(context, name, default)


def compute_shares(cohort: pd.DataFrame, year_range) -> pd.DataFrame:
    """Return one row per year in ``year_range`` with ``n`` and each arrangement's share."""
    start, end = (int(year) for year in year_range)
    years = range(start, end + 1)
    answered = cohort.loc[
        cohort["work_arrangement"].isin(WORK_ARRANGEMENTS), ["year", "work_arrangement"]
    ]
    counts = (
        pd.crosstab(answered["year"], answered["work_arrangement"])
        .reindex(index=years, columns=list(WORK_ARRANGEMENTS), fill_value=0)
    )
    n = counts.sum(axis=1)
    shares = counts.div(n.where(n > 0), axis=0).fillna(0.0)
    shares.insert(0, "n", n)
    shares.index.name = "year"
    return shares


def render(ax, cohort: pd.DataFrame, context) -> None:
    """Draw the work-arrangement shares into ``ax``; safe to call repeatedly."""
    ax.clear()
    year_range = _context_value(context, "year_range")
    min_n = _context_value(context, "min_sample_size", DEFAULT_MIN_SAMPLE_SIZE)
    if min_n is None:
        min_n = DEFAULT_MIN_SAMPLE_SIZE
    shares = compute_shares(cohort, year_range)
    surface = ax.get_facecolor()

    rows = list(shares.index)[::-1]  # earliest year at the top
    for position, year in enumerate(rows):
        n = int(shares.at[year, "n"])
        if n < min_n:
            ax.barh(position, 1.0, height=0.6, color="none", edgecolor=GRID, linewidth=1)
            note = "No responses" if n == 0 else f"Too few responses (n = {n:,} < {min_n})"
            ax.text(0.5, position, note, ha="center", va="center",
                    fontsize=9, color=TEXT_SECONDARY)
            continue
        left = 0.0
        for arrangement in WORK_ARRANGEMENTS:
            share = float(shares.at[year, arrangement])
            ax.barh(position, share, left=left, height=0.6, color=COLORS[arrangement],
                    edgecolor=surface, linewidth=1.5, label=arrangement)
            if share >= MIN_LABEL_SHARE:
                ax.text(left + share / 2, position, f"{share:.0%}", ha="center",
                        va="center", fontsize=9, color=TEXT_PRIMARY)
            left += share
        ax.text(1.01, position, f"n = {n:,}", ha="left", va="center",
                fontsize=9, color=TEXT_SECONDARY)

    ax.set_yticks(range(len(rows)), [str(year) for year in rows])
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Share of respondents who answered", color=TEXT_SECONDARY)
    ax.set_title(TITLE, loc="left", color=TEXT_PRIMARY, fontsize=11, pad=26)
    ax.tick_params(colors=TEXT_SECONDARY, length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)

    handles, labels = ax.get_legend_handles_labels()
    unique = dict(zip(labels, handles))
    if unique:
        ax.legend(unique.values(), unique.keys(), loc="lower left",
                  bbox_to_anchor=(0, 1.04), ncol=len(unique), frameon=False,
                  fontsize=9, labelcolor=TEXT_SECONDARY, handlelength=1, borderaxespad=0)
