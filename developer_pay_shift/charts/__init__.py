"""Shared interface for charts embedded in the app."""

from collections.abc import Callable
from dataclasses import dataclass

import pandas as pd
from matplotlib.axes import Axes

DEFAULT_MIN_SAMPLE_SIZE = 50


@dataclass(frozen=True)
class ChartContext:
    year_range: tuple[int, int]
    details_year: int | None
    min_sample_size: int
    compensation_units: str


ChartRenderer = Callable[[Axes, pd.DataFrame, ChartContext], None]
