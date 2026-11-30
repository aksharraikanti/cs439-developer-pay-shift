import unittest
from unittest.mock import patch

import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from developer_pay_shift.charts import ChartContext
from developer_pay_shift.charts.compensation_boxplots import render
from developer_pay_shift.data import COMPENSATION_COLUMN, WORK_ARRANGEMENTS

TEST_COLUMNS = ["year", "work_arrangement", COMPENSATION_COLUMN]


def frame(*groups, extra=()):
    rows = [
        (2025, arrangement, value)
        for arrangement, values in zip(WORK_ARRANGEMENTS, groups)
        for value in values
    ]
    return pd.DataFrame([*rows, *extra], columns=TEST_COLUMNS)


class BoxPlotTests(unittest.TestCase):
    def setUp(self):
        figure = Figure()
        self.canvas = FigureCanvasAgg(figure)
        self.ax = figure.subplots()

    def draw(self, rows, minimum=50, year=2025):
        calls = []
        boxplot = self.ax.boxplot

        def record(*args, **kwargs):
            artists = boxplot(*args, **kwargs)
            calls.append(artists)
            return artists

        context = ChartContext((2023, 2025), year, minimum, "test 2025 USD")
        with patch.object(self.ax, "boxplot", side_effect=record):
            render(self.ax, rows, context)
            self.canvas.draw()
        return calls[0] if calls else None

    def labels(self):
        return [label.get_text() for label in self.ax.get_xticklabels()]

    def messages(self):
        return [message.get_text() for message in self.ax.texts]

    def assert_box(self, artists, index, low, median, high):
        vertices = artists["boxes"][index].get_path().vertices[:, 1]
        self.assertEqual((min(vertices), max(vertices)), (low, high))
        self.assertEqual(list(artists["medians"][index].get_ydata()), [median, median])

    def test_quartiles_use_linear_interpolation_on_valid_selected_year_values(self):
        rows = frame(
            [40, 10, 30, 20, None, "", "bad", "NaN", "inf", "-inf", 0, -5],
            [20, 50, 20, 10, 30],
            [12, 12, 12],
            extra=[(2024, "Remote", 999), (2025, "Unknown", 999), (2025, None, 999)],
        )
        artists = self.draw(rows, minimum=1)
        self.assertEqual(self.labels(), ["Remote\nn = 4", "Hybrid/Flexible\nn = 5", "In Person\nn = 3"])
        self.assertEqual(self.ax.get_ylabel(), "Annual pay (test 2025 USD) · log scale")
        self.assertEqual(self.ax.get_yscale(), "log")
        self.assert_box(artists, 0, 17.5, 25, 32.5)
        self.assert_box(artists, 1, 20, 20, 30)
        self.assert_box(artists, 2, 12, 12, 12)

    def test_narrow_pay_range_has_readable_dollar_ticks(self):
        self.draw(frame([71_000, 72_000, 73_000]), minimum=1)
        low, high = self.ax.get_ylim()
        self.assertGreaterEqual(sum(low <= t <= high for t in self.ax.get_yticks()), 2)

    def test_whiskers_and_outliers(self):
        artists = self.draw(frame([10, 20, 30, 40, 1000]), minimum=1)
        self.assert_box(artists, 0, 20, 30, 40)
        self.assertEqual([line.get_ydata()[-1] for line in artists["whiskers"]], [10, 40])
        self.assertEqual(list(artists["fliers"][0].get_ydata()), [1000])

    def test_cutoff_uses_the_same_population_as_the_boxes(self):
        artists = self.draw(frame([*range(1, 50), "bad"], range(1, 51), range(1, 52)))
        self.assertEqual(self.labels(), [
            "Remote\nn = 49\nBelow minimum (50)", "Hybrid/Flexible\nn = 50", "In Person\nn = 51",
        ])
        self.assertEqual(len(artists["boxes"]), 2)
        self.assert_box(artists, 0, 13.25, 25.5, 37.75)
        self.assert_box(artists, 1, 13.5, 26, 38.5)
        self.assertEqual(
            [sum(line.get_xdata()) / 2 for line in artists["medians"]], [2, 3]
        )

    def test_every_group_below_cutoff_and_zero_usable(self):
        self.assertIsNone(self.draw(frame([1], [2, 3], [None, "invalid"])))
        self.assertEqual(self.messages(), ["No work arrangement meets the sample minimum."])
        self.assertEqual(self.labels(), [
            "Remote\nn = 1\nBelow minimum (50)",
            "Hybrid/Flexible\nn = 2\nBelow minimum (50)",
            "In Person\nn = 0\nNo usable pay",
        ])

    def test_empty_selection_and_rerender_clear_previous_boxes_and_messages(self):
        self.draw(frame(range(1, 51)))
        self.assertEqual(len(self.ax.patches), 1)
        self.assertIsNone(self.draw(frame(extra=[(2024, "Remote", 99)])))
        self.assertEqual(len(self.ax.patches), 0)
        self.assertEqual(len(self.ax.lines), 0)
        self.assertEqual(self.messages(), ["No matching survey responses."])
        self.assertTrue(all("n = 0\nNo usable pay" in label for label in self.labels()))
        self.draw(frame([1]), year=None)
        self.assertEqual(self.messages(), ["No supported survey year in the selected range."])
        self.draw(frame([], [10], [20]), minimum=1)
        self.assertTrue(self.ax.axison)
        self.assertEqual(self.messages(), [])
        self.assertEqual(len(self.ax.patches), 2)
