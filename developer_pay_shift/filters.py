"""Shared cohort selection; chart-specific validity checks stay in renderers."""

from dataclasses import dataclass

import pandas as pd

from .data import SUPPORTED_YEARS


@dataclass(frozen=True)
class FilterState:
    """One selection for both tabs; None means all values for that field.

    Country and region are alternatives in the shared geography control.
    min_sample_size travels with the selection but is applied by each renderer
    to its own valid-response count, never to the common cohort.
    """

    year_range: tuple[int, int] = (SUPPORTED_YEARS[0], SUPPORTED_YEARS[-1])
    country: str | None = None
    region: str | None = None
    role: str | None = None
    experience_band: str | None = None
    min_sample_size: int = 50

    def __post_init__(self) -> None:
        if self.country is not None and self.region is not None:
            raise ValueError("Select a country or a region, not both.")
        if self.min_sample_size < 1:
            raise ValueError("Minimum sample size must be positive.")


def filter_cohort(rows: pd.DataFrame, state: FilterState) -> pd.DataFrame:
    """Return a copy of matching export rows, preserving order and row identity.

    Year bounds are inclusive. Reversed bounds and unmatched selections return
    an empty frame with the same columns. Missing values in an unfiltered field
    are retained: a missing salary must not remove a valid AI/share response.
    This expects the canonical categories and numeric years from load_survey.
    """
    start, end = state.year_range
    mask = rows["year"].between(start, end)
    for column in ("country", "region", "role", "experience_band"):
        selected = getattr(state, column)
        if selected is not None:
            mask &= rows[column].eq(selected).fillna(False)
    return rows.loc[mask.fillna(False)].copy()
