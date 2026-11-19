import unittest

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from developer_pay_shift.charts.work_arrangement_shares import (  # noqa: E402
    compute_shares,
    render,
)


def make_cohort():
    rows = (
        [(2023, "Remote")] * 60 + [(2023, "Hybrid/Flexible")] * 30
        + [(2023, "In Person")] * 10 + [(2023, None)] * 25
        + [(2024, "Remote")] * 20 + [(2024, "In Person")] * 5
    )
    return pd.DataFrame(rows, columns=["year", "work_arrangement"])


class ComputeSharesTests(unittest.TestCase):
    def test_shares_exclude_blank_answers_from_denominator(self):
        shares = compute_shares(make_cohort(), (2023, 2025))
        self.assertEqual(shares.at[2023, "n"], 100)
        self.assertAlmostEqual(shares.at[2023, "Remote"], 0.6)
        self.assertAlmostEqual(shares.at[2023, "In Person"], 0.1)

    def test_every_year_in_range_is_present(self):
        shares = compute_shares(make_cohort(), (2023, 2025))
        self.assertEqual(list(shares.index), [2023, 2024, 2025])
        self.assertEqual(shares.at[2025, "n"], 0)
        self.assertAlmostEqual(shares.loc[2023, ["Remote", "Hybrid/Flexible", "In Person"]].sum(), 1.0)


class RenderTests(unittest.TestCase):
    def setUp(self):
        self.figure, self.ax = plt.subplots()
        self.context = {"year_range": (2023, 2025), "min_sample_size": 50}

    def tearDown(self):
        plt.close(self.figure)

    def test_render_does_not_modify_cohort(self):
        cohort = make_cohort()
        before = cohort.copy()
        render(self.ax, cohort, self.context)
        pd.testing.assert_frame_equal(cohort, before)

    def test_render_can_be_called_repeatedly(self):
        cohort = make_cohort()
        render(self.ax, cohort, self.context)
        first = len(self.ax.patches)
        render(self.ax, cohort, self.context)
        self.assertEqual(len(self.ax.patches), first)

    def test_small_years_are_suppressed(self):
        render(self.ax, make_cohort(), self.context)
        texts = [text.get_text() for text in self.ax.texts]
        self.assertIn("Too few responses (n = 25 < 50)", texts)
        self.assertIn("No responses", texts)
        self.assertIn("60%", texts)

    def test_context_object_with_attributes(self):
        class Context:
            year_range = (2023, 2024)
            min_sample_size = 10
        render(self.ax, make_cohort(), Context())
        self.assertIn("n = 25", [text.get_text() for text in self.ax.texts])


if __name__ == "__main__":
    unittest.main()
