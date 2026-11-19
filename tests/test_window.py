import os
import unittest

from PyQt6.QtCore import Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication

from developer_pay_shift.__main__ import create_window
from developer_pay_shift.data import FIXTURE_PATH, load_survey
from developer_pay_shift.window import MainWindow


class WindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = create_window(FIXTURE_PATH)
        self.addCleanup(self.window.close)
        self.window.show()
        self.app.processEvents()

    def choose(self, combo, year):
        combo.setCurrentIndex(combo.findData(year))
        self.app.processEvents()

    def switch_tab(self, index):
        bar = self.window.tabs.tabBar()
        QTest.mouseClick(bar, Qt.MouseButton.LeftButton, pos=bar.tabRect(index).center())
        self.app.processEvents()
        self.assertEqual(self.window.tabs.currentIndex(), index)

    def test_normal_window_layout_and_repeated_tab_switches(self):
        self.assertEqual(self.window.windowTitle(), "The Developer Pay Shift")
        self.assertEqual(self.window.size().width(), 1140)
        self.assertEqual([self.window.tabs.tabText(i) for i in range(2)], ["Trends", "Cohort Details"])
        self.assertTrue(self.window.country_or_region.isEnabled())
        self.assertTrue(self.window.role.isEnabled())
        self.assertTrue(self.window.experience.isEnabled())
        self.assertEqual(self.window.min_sample_size.value(), 50)
        self.assertEqual(self.window.details_year.currentData(), 2025)
        for _ in range(3):
            self.switch_tab(1)
            self.assertTrue(self.window.details_year.isVisible())
            self.assertTrue(self.window.start_year.isVisible())
            panel = self.window.panels["compensation_boxplots"]
            self.assertTrue(panel.canvas.isVisible())
            self.assertEqual(len(panel.axes.patches), 3)
            self.assertIn("synthetic 2025 USD", panel.axes.get_ylabel())
            self.switch_tab(0)
            self.assertFalse(self.window.details_year.isVisible())
            self.assertTrue(self.window.start_year.isVisible())

    def test_work_arrangement_shares_render_and_follow_the_year_filter(self):
        panel = self.window.panels["work_arrangement_shares"]
        self.assertTrue(panel.canvas.isVisible())
        self.assertEqual(len(panel.axes.get_yticklabels()), 3)
        self.choose(self.window.start_year, 2025)
        self.assertEqual([label.get_text() for label in panel.axes.get_yticklabels()], ["2025"])
        self.assertEqual(len(panel.axes.patches), 3)
        self.assertIn("n = 164", [label.get_text() for label in panel.axes.texts])

    def test_year_retention_fallback_and_no_supported_range(self):
        self.switch_tab(1)
        self.choose(self.window.details_year, 2024)
        self.choose(self.window.start_year, 2024)
        self.assertEqual(self.window.details_year.currentData(), 2024)
        self.choose(self.window.start_year, 2025)
        self.assertEqual(self.window.details_year.currentData(), 2025)
        self.choose(self.window.end_year, 2024)
        self.assertTrue(self.window.no_details_year.isVisible())
        self.assertFalse(self.window.details_year.isEnabled())
        self.choose(self.window.start_year, 2023)
        self.assertEqual(self.window.details_year.currentData(), 2024)
        self.assertFalse(self.window.no_details_year.isVisible())

    def test_minimum_redraws_fixture_boxes(self):
        panel = self.window.panels["compensation_boxplots"]
        self.choose(self.window.details_year, 2024)
        self.assertEqual(len(panel.axes.patches), 1)
        self.window.min_sample_size.setValue(49)
        self.assertEqual(len(panel.axes.patches), 2)
        self.window.min_sample_size.setValue(53)
        self.assertEqual(len(panel.axes.patches), 0)

    def test_chart_slots_receive_shared_cohort_and_details_year_slice(self):
        rows = load_survey(FIXTURE_PATH)
        window = MainWindow((2023, 2025), "Test fixture", "test USD")
        self.addCleanup(window.close)
        rendered = {}

        def register(chart):
            def draw(ax, cohort, context):
                rendered[chart] = (list(zip(cohort["year"], cohort["response_id"])), context)

            window.set_renderer(chart, draw)

        register("compensation_trends")
        register("ai_adoption_bars")
        cohort = rows.loc[rows["year"].isin([2023, 2025]) & rows["country"].eq("Canada")]
        window.set_cohort(cohort, (2023, 2025), 51)
        trend_rows, trend_context = rendered["compensation_trends"]
        details_rows, details_context = rendered["ai_adoption_bars"]
        self.assertEqual(details_rows, [row for row in trend_rows if row[0] == 2025])
        self.assertIsNone(trend_context.details_year)
        self.assertEqual(details_context.details_year, 2025)
        self.assertEqual(details_context.min_sample_size, 51)
        self.choose(window.details_year, 2023)
        empty_cohort = cohort.iloc[:0]
        window.set_cohort(empty_cohort, (2023, 2025), 51)
        self.assertEqual(window.details_year.currentData(), 2023)
        self.assertEqual(rendered["ai_adoption_bars"][0], [])
        window.set_cohort(empty_cohort, (2024, 2024), 51)
        self.assertFalse(window.details_year.isEnabled())
        self.assertEqual(window.details_content.currentWidget(), window.no_details_year)
