import unittest

import pandas as pd

from developer_pay_shift.cleaning.work_arrangement import (
    map_work_arrangement,
    unmapped_answers,
)


class WorkArrangementMappingTests(unittest.TestCase):
    def test_2023_2024_answers(self):
        raw = pd.Series(["Remote", "Hybrid (some remote, some in-person)", "In-person"])
        self.assertEqual(
            list(map_work_arrangement(raw)), ["Remote", "Hybrid/Flexible", "In Person"]
        )

    def test_2025_hybrid_and_flexible_answers_merge(self):
        raw = pd.Series([
            "Hybrid (some remote, leans heavy to in-person)",
            "Hybrid (some in-person, leans heavy to flexibility)",
            "Your choice (very flexible, you can come in when you want or just as needed)",
        ])
        self.assertEqual(set(map_work_arrangement(raw)), {"Hybrid/Flexible"})

    def test_blank_and_unknown_answers_stay_missing(self):
        raw = pd.Series([None, "", "Something new"])
        self.assertTrue(map_work_arrangement(raw).isna().all())
        self.assertEqual(unmapped_answers(raw), ["Something new"])

    def test_index_is_preserved(self):
        raw = pd.Series(["Remote", "In-person"], index=[10, 20])
        self.assertEqual(list(map_work_arrangement(raw).index), [10, 20])


if __name__ == "__main__":
    unittest.main()
