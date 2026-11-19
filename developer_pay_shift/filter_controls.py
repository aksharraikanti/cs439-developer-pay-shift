"""Connect the shared PyQt controls to one cohort for both tabs."""

import pandas as pd
from PyQt6.QtCore import QSignalBlocker

from .charts.role_experience_heatmap import EXPERIENCE_BANDS
from .filters import FilterState, filter_cohort
from .window import MainWindow


def connect_shared_filters(window: MainWindow, rows: pd.DataFrame) -> None:
    """Populate controls from the export and redraw via the window's public API.

    Call once when creating the window. Options stay available when another
    filter makes the current cohort empty, allowing the selection to be undone.
    """
    def labels(column):
        return sorted(value for value in rows[column].dropna().unique()
                      if isinstance(value, str) and value.strip())

    geography = window.country_or_region
    with QSignalBlocker(geography):
        geography.clear()
        geography.addItem("All", None)
        for column, title in (("country", "Country"), ("region", "Region")):
            for value in labels(column):
                geography.addItem(f"{title}: {value}", (column, value))

    bands = set(labels("experience_band"))
    for control, values in (
        (window.role, labels("role")),
        (window.experience, [band for band in EXPERIENCE_BANDS if band in bands]),
    ):
        with QSignalBlocker(control):
            control.clear()
            control.addItem("All", None)
            for value in values:
                control.addItem(value, value)
    for control in (geography, window.role, window.experience):
        control.setEnabled(True)
        control.setToolTip("")

    def refresh() -> None:
        selected_geography = geography.currentData()
        geographic_filter = {}
        if selected_geography:
            field, value = selected_geography
            geographic_filter[field] = value
        state = FilterState(
            year_range=(window.start_year.currentData(), window.end_year.currentData()),
            role=window.role.currentData(),
            experience_band=window.experience.currentData(),
            min_sample_size=window.min_sample_size.value(),
            **geographic_filter,
        )
        window.filter_state = state
        window.set_cohort(filter_cohort(rows, state), state.year_range, state.min_sample_size)

    for control in (geography, window.role, window.experience,
                    window.start_year, window.end_year):
        control.currentIndexChanged.connect(refresh)
    window.min_sample_size.valueChanged.connect(refresh)
    refresh()
