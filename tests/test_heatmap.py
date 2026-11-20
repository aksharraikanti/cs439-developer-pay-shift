from types import SimpleNamespace
import unittest

import numpy as np
import pandas as pd
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from developer_pay_shift.charts.role_experience_heatmap import EXPERIENCE_BANDS, render
from developer_pay_shift.data import COMPENSATION_COLUMN


def frame(rows):
    return pd.DataFrame(rows, columns=["year", "role", "experience_band", COMPENSATION_COLUMN])


class HeatmapTests(unittest.TestCase):
    def setUp(self):
        self.figure = Figure(layout="constrained", figsize=(8, 4))
        self.canvas = FigureCanvasAgg(self.figure)
        self.ax = self.figure.subplots()
        # The bootstrap main branch does not yet define Akshar's ChartContext.
        self.context = SimpleNamespace(year_range=(2024, 2025), min_sample_size=3,
                                       compensation_units="2025 USD (synthetic)")

    def draw(self, rows):
        render(self.ax, rows, self.context)
        self.canvas.draw()

    def messages(self):
        return [text.get_text() for text in self.ax.texts]

    def test_median_count_and_threshold_use_only_valid_pay_in_range(self):
        rows = frame([
            (2024, "Full-stack", "6–10", 100_000),
            (2025, "Full-stack", "6–10", 120_000),
            (2025, "Full-stack", "6–10", 200_000),
            *[(2025, "Full-stack", "6–10", pay) for pay in [None, "bad", "inf", 0, -1]],
            (2023, "Full-stack", "6–10", 999_999),
            (2025, "Back-end", "6–10", 90_000),
            (2025, "Back-end", "6–10", 110_000),
            (2025, None, "6–10", 999_999),
            (2025, "", "6–10", 999_999),
            (2025, "Full-stack", None, 999_999),
            (2025, "Full-stack", "unknown", 999_999),
        ])
        original = rows.copy(deep=True)
        self.draw(rows)
        image = self.ax.images[0].get_array()
        self.assertEqual(image.shape, (2, 5))
        self.assertTrue(np.ma.getmaskarray(image)[0, 2])
        self.assertEqual(image[1, 2], 120_000)
        self.assertIn("$120k\nn = 3", self.messages())
        self.assertIn("Below minimum\nn = 2", self.messages())
        self.assertEqual([text.get_text() for text in self.ax.get_xticklabels()],
                         ["0–2", "3–5", "6–10", "11–15", "16+"])
        pd.testing.assert_frame_equal(rows, original)

    def test_all_cells_meeting_cutoff_render_with_counts(self):
        rows = frame([
            (2025, role, band, pay)
            for role in ("Back-end", "Full-stack")
            for band in EXPERIENCE_BANDS
            for pay in (80_000, 100_000, 120_000)
        ])
        self.draw(rows)
        image = self.ax.images[0].get_array()
        self.assertEqual(image.shape, (2, len(EXPERIENCE_BANDS)))
        self.assertEqual(image.count(), image.size)
        self.assertEqual(self.messages(), ["$100k\nn = 3"] * image.size)

    def test_empty_selection_clears_chart_and_can_render_again(self):
        populated = frame([(2025, "Full-stack", "6–10", 100_000)] * 3)
        self.draw(populated)
        self.draw(frame([(2023, "Full-stack", "6–10", 99)]))
        self.assertEqual(len(self.ax.images), 0)
        self.assertEqual(len(self.ax.child_axes), 0)
        self.assertEqual(self.messages(), ["No matching roles in the selected range."])
        self.draw(populated)
        self.assertTrue(self.ax.axison)
        self.assertIn("$100k\nn = 3", self.messages())

    def test_zero_usable_and_below_minimum_are_distinguished(self):
        self.draw(frame([(2025, "Back-end", "6–10", None),
                         (2025, "Full-stack", "6–10", 100_000)]))
        self.assertEqual(np.ma.count(self.ax.images[0].get_array()), 0)
        self.assertIn("No cell meets the sample minimum", self.ax.get_title())
        self.assertIn("No usable pay\nn = 0", self.messages())
        self.assertIn("Below minimum\nn = 1", self.messages())
        self.assertEqual(len(self.ax.child_axes), 0)

    def test_redraw_does_not_accumulate_images_colorbars_or_annotations(self):
        rows = frame([(2025, "Full-stack", "6–10", 100_000)] * 3)
        for _ in range(3):
            self.draw(rows)
            self.assertEqual(len(self.figure.axes), 1)
            self.assertEqual(len(self.ax.child_axes), 1)
            self.assertEqual(len(self.ax.images), 1)
            self.assertEqual(len(self.ax.texts), 5)
