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

        render(axes, cohort, ChartContext((2024, 2024), None, 2, "2025 USD"))
        self.assertEqual(len(axes.lines), 0)
        self.assertIn("No group meets", axes.texts[0].get_text())
