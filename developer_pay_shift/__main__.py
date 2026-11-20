"""Launch the desktop app with the synthetic fixture or a cleaned survey CSV."""

import argparse
import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from .charts import ai_adoption_bars, compensation_boxplots, compensation_trends, role_experience_heatmap, work_arrangement_shares
from .data import FIXTURE_PATH, load_survey
from .filter_controls import connect_shared_filters
from .window import MainWindow


def create_window(csv_path: Path) -> MainWindow:
    rows = load_survey(csv_path)
    fixture = csv_path.resolve() == FIXTURE_PATH
    source = "Synthetic development data" if fixture else f"Survey data · {csv_path.name}"
    units = "synthetic 2025 USD" if fixture else "inflation-adjusted 2025 USD"
    window = MainWindow(tuple(rows["year"].unique()), source, units)
    window.set_renderer("compensation_trends", compensation_trends.render)
    window.set_renderer("compensation_boxplots", compensation_boxplots.render)
    window.set_renderer("role_experience_heatmap", role_experience_heatmap.render)
    window.set_renderer("ai_adoption_bars", ai_adoption_bars.render)
    window.set_renderer("work_arrangement_shares", work_arrangement_shares.render)
    connect_shared_filters(window, rows)
    return window


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--csv", type=Path, default=FIXTURE_PATH,
                        help="Cleaned CSV conforming to the team schema (default: synthetic fixture)")
    mode.add_argument("--download", action="store_true",
                      help="Download the official surveys and build the cleaned CSV")
    args = parser.parse_args(argv)
    if args.download:
        from .cleaning.build_export import main as build_export

        build_export(["--download"])
        return 0

    app = QApplication(sys.argv[:1])
    try:
        window = create_window(args.csv)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
