import tempfile
import unittest
from pathlib import Path

import pandas as pd

from developer_pay_shift.cleaning import geography
from developer_pay_shift.cleaning.build_export import build_export
from developer_pay_shift.data import COLUMNS, COMPENSATION_COLUMN, load_survey

PRO = "I am a developer by profession"


def write_raw(directory: Path, year: int, rows: list[dict]) -> None:
    folder = directory / str(year)
    folder.mkdir(parents=True)
    pd.DataFrame(rows).to_csv(folder / "results.csv", index=False)


def raw_row(response_id, remote, **overrides):
    row = {
        "ResponseId": response_id, "MainBranch": PRO,
        "Country": "United States of America", "DevType": "Developer, full-stack",
        "WorkExp": "7", "RemoteWork": remote, "ConvertedCompYearly": "100000",
        "AISelect": "Yes",
    }
    row.update(overrides)
    return row


class BuildExportTests(unittest.TestCase):
    def build(self):
        with tempfile.TemporaryDirectory() as directory:
            raw_dir = Path(directory)
            write_raw(raw_dir, 2023, [
                raw_row(1, "Remote", WorkExp="0"),
                raw_row(2, "In-person", WorkExp="12", DevType="Engineering manager"),
                raw_row(3, "Remote", MainBranch="I am learning to code"),
            ])
            write_raw(raw_dir, 2024, [raw_row(1, "Hybrid (some remote, some in-person)")])
            write_raw(raw_dir, 2025, [
                raw_row(1, "Your choice (very flexible, you can come in when you want or just as needed)",
                        AISelect="Yes, I use AI tools weekly"),
                raw_row(2, None, Country="Nomadic", AISelect="No, but I plan to soon",
                        WorkExp=None, ConvertedCompYearly="invalid"),
            ])
            export, report = build_export(raw_dir)
            output = raw_dir / "export.csv"
            export.to_csv(output, index=False, encoding="utf-8")
            loaded = load_survey(output)
        return export, report, loaded

    def test_export_matches_contract_and_loads(self):
        export, _, loaded = self.build()
        self.assertEqual(list(export.columns), list(COLUMNS))
        self.assertEqual(len(loaded), 5)  # the student is dropped

    def test_export_adjusts_pay_to_2025_usd_and_keeps_invalid_pay_missing(self):
        export, _, loaded = self.build()
        for frame in (export, loaded):
            pay = frame[COMPENSATION_COLUMN]
            self.assertEqual(pay.iloc[:4].round(2).tolist(),
                             [105_658.32, 105_658.32, 102_631.27, 100_000])
            self.assertTrue(pd.isna(pay.iloc[4]))

    def test_fields_are_mapped(self):
        export, _, _ = self.build()
        first = export.iloc[0]
        self.assertEqual(first["country"], "United States")
        self.assertEqual(first["region"], "North America")
        self.assertEqual(first["role"], "Full-stack")
        self.assertEqual(first["experience_band"], "0–2")
        self.assertEqual(export.iloc[1]["experience_band"], "11–15")
        self.assertEqual(list(export["work_arrangement"].fillna("")),
                         ["Remote", "In Person", "Hybrid/Flexible", "Hybrid/Flexible", ""])
        self.assertTrue(pd.isna(export.iloc[1]["role"]))  # unmapped role stays blank
        self.assertTrue(pd.isna(export.iloc[4]["experience_band"]))  # blank is not zero
        self.assertEqual(list(export.loc[export.year == 2025, "ai_adoption"]),
                         ["Using", "Planning"])

    def test_report_flags_country_without_region(self):
        _, report, _ = self.build()
        self.assertIn("Nomadic", report)


class GeographyTests(unittest.TestCase):
    def test_every_region_list_entry_is_unique(self):
        countries = [c for region in geography.REGIONS
                     for c, r in geography.COUNTRY_TO_REGION.items() if r == region]
        self.assertEqual(len(countries), len(set(countries)))

    def test_renamed_countries_have_regions(self):
        for canonical in set(geography.COUNTRY_RENAMES.values()):
            self.assertIn(canonical, geography.COUNTRY_TO_REGION, canonical)


if __name__ == "__main__":
    unittest.main()
