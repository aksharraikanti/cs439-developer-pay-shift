import unittest

import numpy as np
import pandas as pd
from matplotlib.figure import Figure

from developer_pay_shift.charts import ChartContext
from developer_pay_shift.charts.compensation_trends import render
from developer_pay_shift.data import COMPENSATION_COLUMN


class CompensationTrendsTests(unittest.TestCase):
    def test_medians_use_valid_pay_and_leave_a_gap_below_cutoff(self):
        cohort = pd.DataFrame({
            "year": [2023, 2023, 2024, 2024, 2024, 2025, 2025, 2025],
            "work_arrangement": ["Remote"] * 7 + ["Unknown"],
            COMPENSATION_COLUMN: [80_000, 120_000, 95_000, 0, np.inf, 100_000, 140_000, 200_000],
        })
        axes = Figure().subplots()
        render(axes, cohort, ChartContext((2023, 2025), None, 2, "2025 USD"))
        remote = next(line for line in axes.lines if line.get_label() == "Remote")
        np.testing.assert_array_equal(remote.get_xdata(), [2023, 2024, 2025])
        np.testing.assert_allclose(remote.get_ydata(), [100_000, np.nan, 120_000])

        intervals = axes.collections[1].get_segments()
        np.testing.assert_allclose(intervals[0], [[2023, 90_000], [2023, 110_000]])
        self.assertEqual(len(intervals[1]), 0)
        np.testing.assert_allclose(intervals[2], [[2025, 110_000], [2025, 130_000]])
        self.assertEqual(len(axes.collections[0].get_paths()), 2)
        self.assertEqual([tick.get_text() for tick in axes.get_xticklabels()],
                         ["2023\n2 / 0 / 0", "2024\n1 / 0 / 0", "2025\n2 / 0 / 0"])

        render(axes, cohort, ChartContext((2024, 2024), None, 2, "2025 USD"))
        self.assertEqual(len(axes.lines), 0)
        self.assertIn("No group meets", axes.texts[0].get_text())
        self.assertEqual(len(axes.collections), 0)
        self.assertEqual(axes.get_xticklabels()[0].get_text(), "2024\n1 / 0 / 0")

    def test_band_spans_adjacent_eligible_years(self):
        rows = [(year, "Remote", pay + offset)
                for year, offset in [(2023, 0), (2024, 100)]
                for pay in [10, 20, 30, 40, 50]]
        cohort = pd.DataFrame(rows, columns=["year", "work_arrangement", COMPENSATION_COLUMN])
        axes = Figure().subplots()
        render(axes, cohort, ChartContext((2023, 2024), None, 5, "2025 USD"))
        paths = axes.collections[0].get_paths()
        self.assertEqual(len(paths), 1)
        self.assertEqual(set(map(tuple, paths[0].vertices)),
                         {(2023, 20), (2023, 40), (2024, 120), (2024, 140)})
