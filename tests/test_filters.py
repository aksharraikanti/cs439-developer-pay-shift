from dataclasses import replace
import unittest

import pandas as pd

from developer_pay_shift.data import COLUMNS, FIXTURE_PATH, load_survey
from developer_pay_shift.filters import FilterState, filter_cohort


class FilterTests(unittest.TestCase):
    def setUp(self):
        self.rows = pd.DataFrame([
            (2023, "same-id", "United States", "North America", "Full-stack", "6–10", "Remote", 100_000, "Using"),
            (2024, "missing-pay", "United States", "North America", "Full-stack", "6–10", "Hybrid/Flexible", None, "Using"),
            (2025, "same-id", "United States", "North America", "Full-stack", "6–10", None, 120_000, None),
            (2024, "canada", "Canada", "North America", "Full-stack", "6–10", "Remote", 90_000, "Planning"),
            (2024, "other-role", "United States", "North America", "Back-end", "6–10", "Remote", 110_000, "Using"),
            (2024, "other-band", "United States", "North America", "Full-stack", "3–5", "In Person", 80_000, "No plans"),
            (2024, "missing-categories", None, None, None, None, None, None, "Using"),
        ], columns=COLUMNS)

    def test_default_keeps_fixture_and_does_not_apply_salary_validity_or_minimum(self):
        fixture = load_survey(FIXTURE_PATH)
        pd.testing.assert_frame_equal(filter_cohort(fixture, FilterState()), fixture)
        result = filter_cohort(self.rows, FilterState(min_sample_size=1_000_000))
        pd.testing.assert_frame_equal(result, self.rows)

    def test_combined_filters_include_both_year_boundaries_and_keep_missing_pay(self):
        state = FilterState(year_range=(2023, 2024), country="United States",
                            role="Full-stack", experience_band="6–10")
        result = filter_cohort(self.rows, state)
        self.assertEqual(result.response_id.tolist(), ["same-id", "missing-pay"])
        self.assertTrue(pd.isna(result.iloc[1].annual_compensation_2025_usd))
        self.assertEqual(result.iloc[1].ai_adoption, "Using")

    def test_region_and_country_select_different_populations(self):
        region = filter_cohort(self.rows, FilterState(region="North America"))
        country = filter_cohort(self.rows, FilterState(country="United States"))
        self.assertEqual(len(region), 6)
        self.assertEqual(len(country), 5)
        self.assertIn("canada", region.response_id.tolist())
        self.assertNotIn("canada", country.response_id.tolist())
        self.assertEqual(len(filter_cohort(self.rows, FilterState(country="North America"))), 0)

    def test_reset_retains_missing_categories_and_response_ids_across_years(self):
        selected = FilterState(country="Canada", role="Back-end", year_range=(2024, 2024))
        self.assertTrue(filter_cohort(self.rows, selected).empty)
        reset = filter_cohort(self.rows, FilterState())
        self.assertIn("missing-categories", reset.response_id.tolist())
        same_id = reset.loc[reset.response_id.eq("same-id")]
        self.assertEqual(same_id.year.tolist(), [2023, 2025])

    def test_empty_and_reversed_ranges_preserve_schema(self):
        for state in (FilterState(country="Unknown"), FilterState(year_range=(2025, 2023))):
            result = filter_cohort(self.rows, state)
            self.assertTrue(result.empty)
            self.assertEqual(result.columns.tolist(), list(COLUMNS))
        pd.testing.assert_frame_equal(filter_cohort(self.rows.iloc[:0], FilterState()), self.rows.iloc[:0])

    def test_selection_changes_do_not_mutate_source_or_previous_state(self):
        original = self.rows.copy(deep=True)
        first = FilterState(country="Canada")
        second = replace(first, country="United States", year_range=(2025, 2025))
        result = filter_cohort(self.rows, second)
        self.assertEqual(result.response_id.tolist(), ["same-id"])
        result.loc[:, "role"] = "Changed in returned frame"
        pd.testing.assert_frame_equal(self.rows, original)
        self.assertEqual(first.country, "Canada")
        self.assertEqual(first.year_range, (2023, 2025))

    def test_ambiguous_geography_and_invalid_sample_minimum_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "country or a region"):
            FilterState(country="United States", region="North America")
        for minimum in (0, -1):
            with self.assertRaisesRegex(ValueError, "must be positive"):
                FilterState(min_sample_size=minimum)
