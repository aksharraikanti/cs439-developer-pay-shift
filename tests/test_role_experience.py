import unittest

import pandas as pd

from developer_pay_shift.cleaning.role_experience import (
    ROLE_GROUPS,
    map_experience_band,
    map_role,
    unmapped_roles,
)


class RoleTests(unittest.TestCase):
    def test_seven_groups(self):
        self.assertEqual(len(ROLE_GROUPS), 7)

    def test_crosswalk_and_unmapped(self):
        raw = pd.Series(["Developer, full-stack", "Developer, game or graphics",
                         "Engineering manager", None])
        mapped = map_role(raw)
        self.assertEqual(mapped[0], "Full-stack")
        self.assertEqual(mapped[1], "Desktop / embedded / games")
        self.assertTrue(mapped[2:].isna().all())
        self.assertEqual(unmapped_roles(raw).to_dict(), {"Engineering manager": 1})


class ExperienceTests(unittest.TestCase):
    def test_band_edges(self):
        raw = pd.Series(["0", "2", "3", "5", "6", "10", "11", "15", "16", "50"])
        self.assertEqual(list(map_experience_band(raw)),
                         ["0–2", "0–2", "3–5", "3–5", "6–10", "6–10",
                          "11–15", "11–15", "16+", "16+"])

    def test_blank_and_invalid_stay_missing(self):
        raw = pd.Series([None, "", "-1", "2.5", "abc", "inf", "-inf"])
        self.assertTrue(map_experience_band(raw).isna().all())


if __name__ == "__main__":
    unittest.main()
