from dataclasses import replace
import unittest

from matplotlib.figure import Figure
import pandas as pd

from developer_pay_shift.charts import ChartContext
from developer_pay_shift.charts.ai_adoption_bars import render


class AIAdoptionBarTests(unittest.TestCase):
    def setUp(self):
        self.ax = Figure().subplots()
        self.context = ChartContext((2023, 2025), 2025, 50, "test USD")
        self.rows = pd.DataFrame(
            [(2025, "Remote", "Using")] * 30
            + [(2025, "Remote", "Planning")] * 15
            + [(2025, "Remote", "No plans")] * 5
            + [(2025, "Remote", None), (2025, "Remote", "Unexpected")]
            + [(2024, "Remote", "No plans")] * 20
            + [(2025, "Hybrid/Flexible", "Using")] * 49
            + [(2025, "In Person", None)],
            columns=["year", "work_arrangement", "ai_adoption"],
        )

    def test_selected_year_and_valid_answers_determine_shares_and_counts(self):
        render(self.ax, self.rows, self.context)
        self.assertEqual(self.labels(), [
            "Remote\nn = 50",
            "Hybrid/Flexible\nn = 49\nBelow minimum (50)",
            "In Person\nn = 0\nNo AI responses",
        ])
        self.assertEqual([bars[0].get_width() for bars in self.ax.containers], [60, 30, 10])
        self.assertTrue(all(bar.get_width() == 0
                            for bars in self.ax.containers for bar in bars[1:]))

    def test_all_suppressed_preserves_counts_and_recovers_on_redraw(self):
        render(self.ax, self.rows, replace(self.context, details_year=None))
        self.assertFalse(self.ax.axison)
        render(self.ax, self.rows, replace(self.context, min_sample_size=51))
        self.assertTrue(self.ax.axison)
        self.assertEqual(len(self.ax.patches), 0)
        self.assertIn("Remote\nn = 50\nBelow minimum (51)", self.labels())
        self.assertIn("In Person\nn = 0\nNo AI responses", self.labels())
        self.assertEqual([item.get_text() for item in self.ax.texts],
                         ["No work arrangement meets the sample minimum."])
        render(self.ax, self.rows, self.context)
        self.assertEqual(len(self.ax.containers), 3)
        self.assertGreater(len(self.ax.get_xticks()), 0)

    def labels(self):
        return [label.get_text() for label in self.ax.get_yticklabels()]
