import tempfile
import unittest
from pathlib import Path

from developer_pay_shift.data import FIXTURE_PATH, SUPPORTED_YEARS, load_survey


class SurveyLoadTests(unittest.TestCase):
    def test_fixture_loads_all_pilot_years(self):
        rows = load_survey(FIXTURE_PATH)
        self.assertEqual(set(rows["year"]), set(SUPPORTED_YEARS))
        self.assertFalse(rows.duplicated(["year", "response_id"]).any())

    def test_missing_column_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.csv"
            path.write_text("year\n2025\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "annual_compensation_2025_usd"):
                load_survey(path)
