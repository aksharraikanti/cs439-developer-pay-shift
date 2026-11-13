"""Compare the chart with independent calculations for two 2025 cohorts."""

import argparse
import csv
import math
from pathlib import Path
from unittest.mock import patch

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from developer_pay_shift.charts import ChartContext, DEFAULT_MIN_SAMPLE_SIZE
from developer_pay_shift.charts.compensation_boxplots import render
from developer_pay_shift.data import load_survey

ARRANGEMENTS = ("Remote", "Hybrid/Flexible", "In Person")
PAY = "annual_compensation_2025_usd"


def read_reference(path, country, role, experience):
    groups = {arrangement: [] for arrangement in ARRANGEMENTS}
    with path.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            if (row["year"], row["country"], row["role"]) != ("2025", country, role):
                continue
            if experience is not None and row["experience_band"] != experience:
                continue
            group = row["work_arrangement"]
            if group not in groups:
                continue
            try:
                value = float(row[PAY])
            except (TypeError, ValueError):
                continue
            if math.isfinite(value) and value > 0:
                groups[group].append(value)
    return groups


def quartiles(values):
    ordered = sorted(values)
    result = []
    for quantile in (0.25, 0.5, 0.75):
        rank = (len(ordered) - 1) * quantile
        low, high = ordered[math.floor(rank)], ordered[math.ceil(rank)]
        result.append(low + (rank % 1) * (high - low))
    return tuple(result)


def compare(path, rows, country, role, experience, minimum):
    expected = read_reference(path, country, role, experience)
    cohort = rows.loc[rows["country"].eq(country) & rows["role"].eq(role)]
    if experience is not None:
        cohort = cohort.loc[cohort["experience_band"].eq(experience)]
    if not cohort["year"].eq(2025).any():
        raise SystemExit(f"No 2025 rows for {country} / {role} / {experience or 'all experience'}. "
                         "Check labels against the data dictionary.")

    figure = Figure()
    canvas = FigureCanvasAgg(figure)
    ax = figure.subplots()
    plotted = []
    boxplot = ax.boxplot

    def capture(*args, **kwargs):
        artists = boxplot(*args, **kwargs)
        for position, box, median in zip(kwargs["positions"], artists["boxes"], artists["medians"]):
            box_y = box.get_path().vertices[:, 1]
            plotted.append((position, (min(box_y), median.get_ydata()[0], max(box_y))))
        return artists

    with patch.object(ax, "boxplot", side_effect=capture):
        render(ax, cohort, ChartContext((2025, 2025), 2025, minimum, "2025 USD"))
        canvas.draw()

    print(f"{country} / {role} / {experience or 'all experience'} (2025)")
    labels = []
    reference_boxes = []
    for position, (arrangement, values) in enumerate(expected.items(), start=1):
        count = len(values)
        statistics = quartiles(values) if values else ()
        label = f"{arrangement}\nn = {count:,}"
        status = "plotted"
        if count == 0:
            label += "\nNo usable pay"
            status = "no usable pay"
        elif count < minimum:
            label += f"\nBelow minimum ({minimum:,})"
            status = "below minimum"
        else:
            reference_boxes.append((position, statistics))
        labels.append(label)
        formatted = " / ".join(f"{value:,.2f}" for value in statistics) or "—"
        print(f"  {arrangement:<15} n={count:<5} Q1 / median / Q3 {formatted} ({status})")

    actual_labels = [label.get_text() for label in ax.get_xticklabels()]
    if labels != actual_labels:
        raise SystemExit(f"Rendered labels differ from the reference: {actual_labels!r}")
    if len(reference_boxes) != len(plotted):
        raise SystemExit(f"Expected {len(reference_boxes)} boxes, rendered {len(plotted)}.")
    for (position, expected_stats), (actual_position, actual_stats) in zip(reference_boxes, plotted):
        if position != actual_position or any(
            not math.isclose(expected, actual, rel_tol=1e-12)
            for expected, actual in zip(expected_stats, actual_stats)
        ):
            raise SystemExit(f"Box {position}: expected {expected_stats}, rendered {actual_stats}.")
    print("  Rendered labels and box statistics match.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--country", default="United States")
    parser.add_argument("--full-stack-role", default="Full-stack")
    parser.add_argument("--back-end-role", default="Back-end")
    parser.add_argument("--experience", default="6–10")
    parser.add_argument("--minimum", type=int, default=DEFAULT_MIN_SAMPLE_SIZE)
    args = parser.parse_args()
    if args.minimum < 1:
        parser.error("--minimum must be at least 1")
    rows = load_survey(args.csv)
    compare(args.csv, rows, args.country, args.full_stack_role, None, args.minimum)
    compare(args.csv, rows, args.country, args.back_end_role, args.experience, args.minimum)


if __name__ == "__main__":
    main()
