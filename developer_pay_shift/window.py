"""PyQt layout and chart slots for both tabs."""

from dataclasses import replace

import pandas as pd
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PyQt6.QtCore import QSignalBlocker, Qt
from PyQt6.QtWidgets import (
    QComboBox, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QMainWindow,
    QSpinBox, QStackedLayout, QTabWidget, QVBoxLayout, QWidget,
)

from .charts import ChartContext, ChartRenderer, DEFAULT_MIN_SAMPLE_SIZE
from .data import SUPPORTED_YEARS

TRENDS_CHARTS = {
    "compensation_trends": "Compensation trends",
    "work_arrangement_shares": "Work-arrangement shares",
    "role_experience_heatmap": "Role × experience heatmap",
}
DETAILS_CHARTS = {
    "compensation_boxplots": "Annual compensation by work arrangement",
    "ai_adoption_bars": "AI adoption by work arrangement",
}


class ChartPanel(QGroupBox):
    def __init__(self, title: str):
        super().__init__(title)
        self.renderer: ChartRenderer | None = None
        self.canvas: FigureCanvasQTAgg | None = None
        self.content = QStackedLayout(self)
        pending = QLabel("Chart pending")
        pending.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content.addWidget(pending)

    def set_renderer(self, renderer: ChartRenderer) -> None:
        self.renderer = renderer
        if self.canvas is None:
            self.canvas = FigureCanvasQTAgg(Figure(layout="constrained", facecolor="white"))
            self.canvas.setMinimumSize(360, 220)
            self.axes = self.canvas.figure.subplots()
            self.content.addWidget(self.canvas)
        self.content.setCurrentWidget(self.canvas)

    def render(self, cohort: pd.DataFrame, context: ChartContext) -> None:
        if self.renderer is not None and self.canvas is not None:
            self.renderer(self.axes, cohort, context)
            self.canvas.draw_idle()


class MainWindow(QMainWindow):
    def __init__(self, supported_years: tuple[int, ...], source: str, compensation_units: str):
        super().__init__()
        self.setWindowTitle("The Developer Pay Shift")
        self.resize(1140, 690)
        self.supported_years = tuple(year for year in SUPPORTED_YEARS if year in supported_years)
        self.compensation_units = compensation_units
        self.cohort: pd.DataFrame | None = None

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(10)
        layout.addWidget(QLabel(source))
        layout.addWidget(self._make_controls())
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs, 1)

        self.panels = {
            key: ChartPanel(title) for key, title in (TRENDS_CHARTS | DETAILS_CHARTS).items()
        }
        self.tabs.addTab(self._make_trends(), "Trends")
        self.tabs.addTab(self._make_details(), "Cohort Details")
        self.details_year.currentIndexChanged.connect(self._render_details)

    def _make_controls(self) -> QGroupBox:
        group = QGroupBox("Shared controls")
        grid = QGridLayout(group)
        self.country_or_region = QComboBox()
        self.role = QComboBox()
        self.experience = QComboBox()
        self.start_year = QComboBox()
        self.end_year = QComboBox()
        self.min_sample_size = QSpinBox()
        for control in (self.start_year, self.end_year):
            for year in SUPPORTED_YEARS:
                control.addItem(str(year), year)
        self.end_year.setCurrentIndex(self.end_year.count() - 1)
        self.min_sample_size.setRange(1, 1_000_000)
        self.min_sample_size.setValue(DEFAULT_MIN_SAMPLE_SIZE)

        for control in (self.country_or_region, self.role, self.experience):
            control.addItem("All")
            control.setEnabled(False)
            control.setToolTip("Available once shared filtering is connected.")

        fields = (
            ("Country or region", self.country_or_region), ("Role", self.role),
            ("Professional experience", self.experience), ("From year", self.start_year),
            ("Through year", self.end_year), ("Minimum valid responses", self.min_sample_size),
        )
        for column, (name, control) in enumerate(fields):
            label = QLabel(name)
            label.setBuddy(control)
            control.setAccessibleName(name)
            grid.addWidget(label, 0, column)
            grid.addWidget(control, 1, column)
        return group

    def _make_trends(self) -> QWidget:
        tab = QWidget()
        grid = QGridLayout(tab)
        grid.addWidget(self.panels["compensation_trends"], 0, 0)
        grid.addWidget(self.panels["work_arrangement_shares"], 1, 0)
        grid.addWidget(self.panels["role_experience_heatmap"], 0, 1, 2, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setRowStretch(0, 1)
        grid.setRowStretch(1, 1)
        return tab

    def _make_details(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        picker = QHBoxLayout()
        self.details_year = QComboBox()
        self.details_year.setAccessibleName("Survey year")
        label = QLabel("Survey year")
        label.setBuddy(self.details_year)
        picker.addWidget(label)
        picker.addWidget(self.details_year)
        picker.addStretch()
        layout.addLayout(picker)

        self.details_content = QStackedLayout()
        layout.addLayout(self.details_content, 1)
        charts = QWidget()
        chart_row = QHBoxLayout(charts)
        chart_row.setContentsMargins(0, 0, 0, 0)
        chart_row.addWidget(self.panels["compensation_boxplots"], 3)
        chart_row.addWidget(self.panels["ai_adoption_bars"], 2)
        self.details_content.addWidget(charts)
        self.no_details_year = QLabel("No supported survey year in the selected range.")
        self.no_details_year.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.details_content.addWidget(self.no_details_year)
        return tab

    def set_renderer(self, chart: str, renderer: ChartRenderer) -> None:
        self.panels[chart].set_renderer(renderer)
        if self.cohort is not None:
            if chart in TRENDS_CHARTS:
                self.panels[chart].render(self.cohort, self.context)
            else:
                self._render_details()

    def set_cohort(
        self, cohort: pd.DataFrame, year_range: tuple[int, int], min_sample_size: int
    ) -> None:
        """Accept the same filtered cohort for both tabs."""
        self.cohort = cohort
        self.context = ChartContext(year_range, None, min_sample_size, self.compensation_units)
        start, end = year_range
        years = [year for year in self.supported_years if start <= year <= end]
        previous = self.details_year.currentData()
        with QSignalBlocker(self.details_year):
            self.details_year.clear()
            for year in years:
                self.details_year.addItem(str(year), year)
            if years:
                selected = previous if previous in years else years[-1]
                self.details_year.setCurrentIndex(self.details_year.findData(selected))
            self.details_year.setEnabled(bool(years))

        for chart in TRENDS_CHARTS:
            self.panels[chart].render(cohort, self.context)
        self._render_details()

    def _render_details(self) -> None:
        year = self.details_year.currentData()
        self.details_content.setCurrentIndex(0 if year is not None else 1)
        if self.cohort is not None and year is not None:
            context = replace(self.context, details_year=year)
            year_rows = self.cohort.loc[self.cohort["year"].eq(year)]
            for chart in DETAILS_CHARTS:
                self.panels[chart].render(year_rows, context)
