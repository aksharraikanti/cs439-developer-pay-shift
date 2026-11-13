"""Launch the desktop app with the synthetic fixture or a cleaned survey CSV."""

import argparse
import sys
from pathlib import Path

import pandas as pd
from PyQt6.QtWidgets import QApplication

from .charts import compensation_boxplots
from .data import FIXTURE_PATH, load_survey
from .window import MainWindow


def connect_preview(window: MainWindow, rows: pd.DataFrame) -> None:
    """Exercise the year and sample controls until shared filtering is integrated."""
    def refresh() -> None:
        start = window.start_year.currentData()
        end = window.end_year.currentData()
        cohort = rows.loc[rows["year"].between(start, end)]
        window.set_cohort(cohort, (start, end), window.min_sample_size.value())

    window.start_year.currentIndexChanged.connect(refresh)
    window.end_year.currentIndexChanged.connect(refresh)
    window.min_sample_size.valueChanged.connect(refresh)
    refresh()


def create_window(csv_path: Path) -> MainWindow:
    rows = load_survey(csv_path)
    fixture = csv_path.resolve() == FIXTURE_PATH
    source = "Synthetic development data" if fixture else f"Survey data · {csv_path.name}"
    units = "synthetic 2025 USD" if fixture else "inflation-adjusted 2025 USD"
    window = MainWindow(tuple(rows["year"].unique()), source, units)
    window.set_renderer("compensation_boxplots", compensation_boxplots.render)
    connect_preview(window, rows)
    return window


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=FIXTURE_PATH,
                        help="Cleaned CSV conforming to the team schema (default: synthetic fixture)")
    args = parser.parse_args(argv)
    app = QApplication(sys.argv[:1])
    try:
        window = create_window(args.csv)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
