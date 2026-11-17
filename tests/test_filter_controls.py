import os
import unittest

import pandas as pd
from PyQt6.QtWidgets import QApplication

from developer_pay_shift.__main__ import create_window
from developer_pay_shift.charts import compensation_boxplots, role_experience_heatmap
from developer_pay_shift.data import COLUMNS, FIXTURE_PATH, load_survey
from developer_pay_shift.filter_controls import connect_shared_filters
from developer_pay_shift.window import MainWindow


class SharedControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.rows = load_survey(FIXTURE_PATH)
        self.window = create_window(FIXTURE_PATH)
        self.addCleanup(self.window.close)
        self.rendered = {}
        # Record the actual inputs while still exercising both real renderers.
        for key, renderer in (("role_experience_heatmap", role_experience_heatmap.render),
                              ("compensation_boxplots", compensation_boxplots.render)):
            def record(ax, cohort, context, key=key, renderer=renderer):
                self.rendered[key] = (cohort.copy(), context)
                renderer(ax, cohort, context)
            self.window.set_renderer(key, record)

    def choose(self, control, value):
        # Qt's findData compares opaque Python tuple objects by identity.
        index = next((i for i in range(control.count()) if control.itemData(i) == value), -1)
        self.assertGreaterEqual(index, 0, f"Missing option {value}")
        control.setCurrentIndex(index)
        self.app.processEvents()

    def assert_both_tabs(self, expected):
        trend, trend_context = self.rendered["role_experience_heatmap"]
        details, details_context = self.rendered["compensation_boxplots"]
        pd.testing.assert_frame_equal(trend, expected)
        pd.testing.assert_frame_equal(details, expected.loc[expected.year.eq(details_context.details_year)])
        self.assertEqual(trend_context.year_range, self.window.filter_state.year_range)
        self.assertIsNone(trend_context.details_year)
        self.assertEqual(trend_context.min_sample_size, details_context.min_sample_size)

    def test_combined_controls_update_real_charts_across_tabs(self):
        self.choose(self.window.country_or_region, ("country", "United States"))
        self.choose(self.window.role, "Full-stack")
        self.choose(self.window.experience, "6–10")
        self.choose(self.window.start_year, 2024)
        expected = self.rows.loc[self.rows.country.eq("United States") & self.rows.role.eq("Full-stack")
                                 & self.rows.experience_band.eq("6–10") & self.rows.year.between(2024, 2025)]
        self.assert_both_tabs(expected)
        self.assertTrue(self.window.panels["role_experience_heatmap"].axes.images)
        self.window.tabs.setCurrentIndex(1)
        self.choose(self.window.details_year, 2024)
        self.assert_both_tabs(expected)
        self.window.tabs.setCurrentIndex(0)
        self.choose(self.window.country_or_region, ("region", "North America"))
        expected = self.rows.loc[self.rows.region.eq("North America") & self.rows.role.eq("Full-stack")
                                 & self.rows.experience_band.eq("6–10") & self.rows.year.between(2024, 2025)]
        self.assertIsNone(self.window.filter_state.country)
        self.assertEqual(self.window.filter_state.region, "North America")
        self.assert_both_tabs(expected)

    def test_sample_minimum_redraws_both_charts_without_pruning_cohort(self):
        self.window.min_sample_size.setValue(1_000_000)
        self.assert_both_tabs(self.rows)
        heatmap = self.window.panels["role_experience_heatmap"].axes
        boxes = self.window.panels["compensation_boxplots"].axes
        self.assertIn("No cell meets", heatmap.get_title())
        self.assertEqual(len(boxes.patches), 0)
        self.assertEqual(self.window.filter_state.min_sample_size, 1_000_000)
        self.window.min_sample_size.setValue(1)
        self.assertTrue(heatmap.images[0].get_array().count())
        self.assertEqual(len(boxes.patches), 3)

    def test_details_year_retention_fallback_and_reversed_range_recovery(self):
        self.choose(self.window.details_year, 2024)
        self.choose(self.window.start_year, 2024)
        self.assertEqual(self.window.details_year.currentData(), 2024)
        self.choose(self.window.start_year, 2025)
        self.assertEqual(self.window.details_year.currentData(), 2025)
        self.choose(self.window.end_year, 2024)
        self.assertTrue(self.window.cohort.empty)
        self.assertFalse(self.window.details_year.isEnabled())
        self.assertEqual(self.window.details_content.currentWidget(), self.window.no_details_year)
        self.choose(self.window.start_year, 2023)
        self.assertEqual(self.window.details_year.currentData(), 2024)
        self.assert_both_tabs(self.rows.loc[self.rows.year.between(2023, 2024)])

    def test_empty_cohort_reset_and_missing_salary_preservation(self):
        rows = pd.DataFrame([
            (2025, "missing-pay", "A", "R", "Full-stack", "6–10", "Remote", None, "Using"),
            (2025, "other", "B", "R", "Back-end", "3–5", "Remote", 100, "Planning"),
        ], columns=COLUMNS)
        window = MainWindow((2025,), "Synthetic control test", "test USD")
        self.addCleanup(window.close)
        received = {}
        def draw(ax, cohort, context):
            received[context.details_year] = cohort.copy()
        window.set_renderer("role_experience_heatmap", draw)
        window.set_renderer("compensation_boxplots", draw)
        connect_shared_filters(window, rows)
        self.choose(window.country_or_region, ("country", "A"))
        self.assertEqual(received[None].response_id.tolist(), ["missing-pay"])
        self.assertEqual(received[2025].response_id.tolist(), ["missing-pay"])
        self.choose(window.role, "Back-end")
        self.assertTrue(received[None].empty)
        self.assertTrue(received[2025].empty)
        self.assertEqual(window.details_year.currentData(), 2025)
        self.choose(window.country_or_region, None)
        self.choose(window.role, None)
        pd.testing.assert_frame_equal(window.cohort, rows)
