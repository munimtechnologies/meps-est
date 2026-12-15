# test_meps_median.py - unit tests of meps_median.py on hand-built data (no network, no data file).
# Made with AI agents working in MV2's name. Copyright 2026 Munim, Inc. Apache-2.0.
import unittest

import meps_median as mm


class FakeDesign:
    """The few things meps_median takes from meps_est.Design."""

    def __init__(self, rows):
        self.rows = rows
        self.n_psu = len(set((h, p) for _, h, p, _ in rows))
        self.n_strata = len(set(h for _, h, _, _ in rows))

    def _variance(self, z):
        return sum(v * v for v in z)


def twenty():
    # x = 1..20, weight 1, two strata of 10 records, five PSUs of two records in each stratum
    rows = []
    for i in range(20):
        h = 1 if i < 10 else 2
        rows.append((1.0, h, (i % 5) + 1, {"x": float(i + 1)}))
    return FakeDesign(rows), [float(i + 1) for i in range(20)]


class TQuantile(unittest.TestCase):
    def test_known_values(self):
        self.assertAlmostEqual(mm.qt975(1), 12.7062047, places=4)
        self.assertAlmostEqual(mm.qt975(8), 2.3060041, places=4)
        self.assertAlmostEqual(mm.qt975(10), 2.2281389, places=4)
        self.assertAlmostEqual(mm.qt975(30), 2.0422725, places=4)

    def test_large_df_close_to_normal_and_decreasing(self):
        self.assertTrue(1.96 < mm.qt975(259) < 1.975)
        self.assertTrue(mm.qt975(50) > mm.qt975(259) > 1.959963)

    def test_no_df(self):
        self.assertIsNone(mm.qt975(0))
        self.assertIsNone(mm.qt975(None))


class InverseCdf(unittest.TestCase):
    def test_smallest_value_reaching_the_share(self):
        xs, cum = [1, 2, 3, 4], [0.25, 0.5, 0.75, 1.0]
        self.assertEqual(mm.inv_cdf(xs, cum, 0.5), 2)      # not the midpoint 2.5
        self.assertEqual(mm.inv_cdf(xs, cum, 0.5000001), 3)
        self.assertEqual(mm.inv_cdf(xs, cum, 1.0), 4)

    def test_beyond_the_end_is_the_last(self):
        self.assertEqual(mm.inv_cdf([1, 2], [0.5, 1.0], 1.5), 2)


class Cell(unittest.TestCase):
    def test_median_value_and_counts(self):
        d, x = twenty()
        r = mm.median_cell(d, [True] * 20, x)
        self.assertEqual(r["value"], 10.0)
        self.assertEqual(r["n"], 20)
        self.assertEqual(r["df_group"], 8)       # 10 PSUs minus 2 strata
        self.assertAlmostEqual(r["phat"], 0.5)

    def test_subgroup_uses_its_own_df(self):
        d, x = twenty()
        member = [i < 10 for i in range(20)]
        r = mm.median_cell(d, member, x)
        self.assertEqual(r["value"], 5.0)
        self.assertEqual(r["n"], 10)
        self.assertEqual(r["df_group"], 4)       # 5 PSUs minus 1 stratum

    def test_weights_move_the_median(self):
        rows = [(w, 1, i + 1, {}) for i, w in enumerate([1.0, 1.0, 1.0, 1.0, 6.0])]
        d = FakeDesign(rows)
        r = mm.median_cell(d, [True] * 5, [1.0, 2.0, 3.0, 4.0, 5.0])
        self.assertEqual(r["value"], 5.0)

    def test_se_hand_computed(self):
        # phat = 0.5, z_i = +-0.025, variance 20 * 0.025^2 = 0.0125, se_p = 0.1118034, t(8) = 2.3060041,
        # interval for the share 0.2422 to 0.7578 -> amounts 5 and 16 -> SE = 11 / (2 * 2.3060041) = 2.38508
        d, x = twenty()
        r = mm.median_cell(d, [True] * 20, x)
        self.assertAlmostEqual(r["se"], 11.0 / (2.0 * 2.3060041), places=3)

    def test_se_none_when_the_interval_leaves_zero_one(self):
        # four records, one PSU each in one stratum: df 3, t(3) = 3.18; the share interval is wide
        rows = [(1.0, 1, i + 1, {}) for i in range(4)]
        r = mm.median_cell(FakeDesign(rows), [True] * 4, [1.0, 2.0, 3.0, 4.0])
        self.assertEqual(r["value"], 2.0)
        self.assertIsNone(r["se"])

    def test_se_none_without_df(self):
        rows = [(1.0, 1, 1, {}), (1.0, 1, 1, {})]
        r = mm.median_cell(FakeDesign(rows), [True, True], [1.0, 2.0])
        self.assertEqual(r["df_group"], 0)
        self.assertIsNone(r["se"])

    def test_empty_cell(self):
        d, x = twenty()
        self.assertIsNone(mm.median_cell(d, [False] * 20, x))


if __name__ == "__main__":
    unittest.main()
