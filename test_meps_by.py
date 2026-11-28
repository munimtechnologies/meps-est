# test_meps_by.py - meps_by.estimate_by must equal meps_est.Design.estimate group by group.
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
import math
import random
import unittest

import meps_by as mb
import meps_est as me

FIELDS = ("n", "pop", "mean", "se_mean", "total", "se_total")


def synthetic(seed=7, n=600):
    """A MEPS-shaped sample: 7 strata (one with a single PSU), 1-4 PSUs each, some weights <= 0,
    skewed spending with many zeros, two overlapping age cuts, region and sex."""
    rnd = random.Random(seed)
    psus = {1: [1, 2], 2: [1, 2, 3], 3: [1], 4: [1, 2, 3, 4], 5: [1, 2], 6: [1, 2, 3], 7: [1, 2]}
    recs = []
    for i in range(n):
        h = rnd.choice(sorted(psus))
        p = rnd.choice(psus[h])
        w = rnd.choice([0.0, -1.0]) if rnd.random() < 0.05 else rnd.uniform(500.0, 30000.0)
        age = rnd.randint(0, 90)
        exp = 0.0 if rnd.random() < 0.15 else round(rnd.lognormvariate(7.5, 1.3))
        recs.append({"PERWT": w, "VARSTR": h, "VARPSU": p, "AGE": age, "SEX": rnd.choice([1, 2]),
                     "REGION": rnd.choice([1, 2, 3, 4]), "TOTEXP": exp})
    return recs


def age_keys(r):
    out = ["lt65" if r["AGE"] < 65 else "ge65"]
    out.append("u18" if r["AGE"] < 18 else ("18-64" if r["AGE"] < 65 else "65+"))
    return out


def close(a, b, rel=1e-12):
    if isinstance(a, int) or isinstance(b, int):
        return a == b
    if math.isnan(a) or math.isnan(b):
        return math.isnan(a) and math.isnan(b)
    return abs(a - b) <= rel * max(abs(a), abs(b), 1e-300)


class EstimateByEqualsEstimate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.design = me.Design(synthetic())

    def check(self, y, keys, domain_of):
        got = mb.estimate_by(self.design, y, keys)
        self.assertTrue(got, "no groups")
        for g, e in got.items():
            ref = self.design.estimate(y, domain_of(g))
            for f in FIELDS:
                self.assertTrue(close(e[f], ref[f]), "group %r field %s: by %r vs estimate %r" % (g, f, e[f], ref[f]))
        return got

    def test_region_total_spending(self):
        got = self.check("TOTEXP", lambda r: [r["REGION"]], lambda g: (lambda r: r["REGION"] == g))
        self.assertEqual(sorted(got), [1, 2, 3, 4])

    def test_overlapping_age_cuts(self):
        got = self.check("TOTEXP", age_keys, lambda g: (lambda r: g in age_keys(r)))
        self.assertEqual(sorted(got), sorted(["lt65", "ge65", "u18", "18-64", "65+"]))

    def test_indicator_and_crossed_groups(self):
        y = lambda r: 1.0 if r["TOTEXP"] > 0 else 0.0
        self.check(y, lambda r: [(r["SEX"], r["REGION"])],
                   lambda g: (lambda r: (r["SEX"], r["REGION"]) == g))

    def test_subset_with_expense(self):
        self.check("TOTEXP", lambda r: ["any"] if r["TOTEXP"] > 0 else None,
                   lambda g: (lambda r: r["TOTEXP"] > 0))

    def test_whole_sample(self):
        got = mb.estimate_by(self.design, "TOTEXP", lambda r: ["all"])["all"]
        ref = self.design.estimate("TOTEXP")
        for f in FIELDS:
            self.assertTrue(close(got[f], ref[f]), f)
        self.assertEqual(got["n"], len(self.design.rows))

    def test_string_key_is_one_group(self):
        got = mb.estimate_by(self.design, "TOTEXP", lambda r: "South" if r["REGION"] == 3 else None)
        self.assertEqual(list(got), ["South"])

    def test_duplicate_keys_count_once(self):
        a = mb.estimate_by(self.design, "TOTEXP", lambda r: ["x", "x"])["x"]
        b = mb.estimate_by(self.design, "TOTEXP", lambda r: ["x"])["x"]
        self.assertEqual(a, b)

    def test_missing_inside_group_raises(self):
        recs = synthetic(n=50)
        recs[0]["TOTEXP"] = None
        recs[0]["PERWT"] = 1000.0
        d = me.Design(recs)
        with self.assertRaises(ValueError):
            mb.estimate_by(d, "TOTEXP", lambda r: ["all"])
        # outside every group a missing value is fine
        mb.estimate_by(d, "TOTEXP", lambda r: None if r["TOTEXP"] is None else ["all"])

    def test_singleton_stratum_adds_nothing(self):
        recs = [{"PERWT": 1.0, "VARSTR": 1, "VARPSU": 1, "TOTEXP": 5.0},
                {"PERWT": 1.0, "VARSTR": 1, "VARPSU": 1, "TOTEXP": 7.0}]
        e = mb.estimate_by(me.Design(recs), "TOTEXP", lambda r: ["all"])["all"]
        self.assertEqual(e["se_total"], 0.0)
        self.assertEqual(e["total"], 12.0)


if __name__ == "__main__":
    unittest.main()
