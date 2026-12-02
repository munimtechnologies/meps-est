# test_meps_use.py - unit tests for meps_use on synthetic MEPS-shaped records (no network).
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
import random
import unittest

import meps_est as me
import meps_use as mu

YEAR = 2022


def synthetic(n=600, seed=20261202):
    rnd = random.Random(seed)
    recs = []
    for i in range(n):
        h = 1 + i % 7
        age = rnd.choice([2, 8, 15, 17, 30, 50, 63, 70, 85, -1])
        r = {
            "PERWT22F": rnd.choice([0.0, 500.0 + rnd.random() * 9000.0]) if i % 37 == 0 else 500.0 + rnd.random() * 9000.0,
            "VARSTR": h, "VARPSU": 1 + (i // 7) % 3,
            "AGE22X": age, "AGE42X": 40, "AGE31X": 40,
            "REGION22": rnd.choice([1, 2, 3, 4, -1]), "REGION42": 3, "REGION31": 3,
            "MARRY22X": rnd.choice([1, 2, 3, 4, 5, 6]), "MARRY42X": 1, "MARRY31X": 1,
            "RACETHX": rnd.choice([1, 2, 3, 4, 5]), "RACEV1X": rnd.choice([1, 2, 3, 4, 6]),
            "SEX": rnd.choice([1, 2]),
            "INSCOV22": rnd.choice([1, 2, 3]),
            "INSURC22": rnd.choice([1, 2, 3]) if 0 <= age < 65 else rnd.choice([4, 5, 6, 7, 8]),
            "POVCAT22": rnd.choice([1, 2, 3, 4, 5]),
            "RTHLTH53": rnd.choice([1, 2, 3, 4, 5, -1]), "RTHLTH42": rnd.choice([1, 2, 3, 4, 5, -1]), "RTHLTH31": 3,
            "MNHLTH53": rnd.choice([1, 2, 3, 4, 5, -1]), "MNHLTH42": 2, "MNHLTH31": 2,
            "EDUCYR": rnd.choice([-1, 8, 11, 12, 13, 16]),
            "EMPST53": rnd.choice([1, 2, 3, 4, -1]), "EMPST42": rnd.choice([1, 4, -1]), "EMPST31": -1,
        }
        parts = {}
        for v in mu.EXP_VARS:
            if v == "TOTEXP":
                continue
            parts[v] = 0 if rnd.random() < 0.55 else rnd.randint(1, 20000)
        for v, x in parts.items():
            r[v + "22"] = x
        r["TOTEXP22"] = sum(parts.values())
        recs.append(r)
    return recs


def member(r, var, level):
    return level == mu.ALL or level in r["groups"][var]


def reference(recs, design):
    """Reference rows computed cell by cell with meps_est.Design.estimate (an independent path)."""
    rows = []
    rnd = random.Random(7)
    levels = {}
    for r in recs:
        for v in mu.DEMO_VARS:
            levels.setdefault(v, set()).update(r["groups"][v])
    pairs = [("ind", "ind"), ("agegrps", "region"), ("insurance", "education"), ("employed", "employed"),
             ("poverty", "mnhlth"), ("race", "health"), ("married", "agegrps")]
    for a, b in pairs:
        for la in sorted(levels[a]) + [mu.ALL]:
            for lb in sorted(levels[b]) + [mu.ALL]:
                if a == "ind" and mu.ALL in (la, lb):
                    continue
                dom = lambda r, a=a, b=b, la=la, lb=lb: member(r, a, la) and member(r, b, lb)
                n = sum(1 for _, _, _, r in design.rows if dom(r))
                if n == 0:
                    continue
                one = design.estimate(lambda r: 1.0, dom)
                pct = design.estimate(lambda r: 1.0 if r["sop"]["Any source"] > 0 else 0.0, dom)
                ex = design.estimate(lambda r: r["sop"]["Any source"], dom)
                cand = [("totPOP", one["total"] / 1e3, one["se_total"] / 1e3),
                        ("pctEXP", pct["mean"] * 100, pct["se_mean"] * 100),
                        ("totEXP", ex["total"] / 1e6, ex["se_total"] / 1e6),
                        ("meanEXP0", ex["mean"], ex["se_mean"])]
                if any(r["sop"]["Any source"] > 0 for _, _, _, r in design.rows if dom(r)):
                    pos = design.estimate(lambda r: r["sop"]["Any source"],
                                          lambda r, dom=dom: dom(r) and r["sop"]["Any source"] > 0)
                    cand.append(("meanEXP", pos["mean"], pos["se_mean"]))
                for stat, v, s in cand:
                    rv, rl, cv, cl = (a, la, b, lb) if rnd.random() < 0.5 else (b, lb, a, la)
                    rows.append({"stat_var": stat, "row_var": rv, "rowLevels": rl, "col_var": cv,
                                 "colLevels": cl, "value": repr(v), "se": repr(s), "sample_size": str(n),
                                 "asterisk": "*" if v > 0 and s / v > 0.3 else ""})
    for a in ("ind", "sex", "insurance"):
        for la in sorted(levels[a]) + ([] if a == "ind" else [mu.ALL]):
            for label in mu.SOP_LABELS:
                dom = lambda r, a=a, la=la: member(r, a, la)
                posdom = lambda r, a=a, la=la, label=label: member(r, a, la) and r["sop"][label] > 0
                n_pos = sum(1 for _, _, _, r in design.rows if posdom(r))
                if n_pos == 0:
                    continue
                ind = design.estimate(lambda r, label=label: 1.0 if r["sop"][label] > 0 else 0.0, dom)
                tot = design.estimate(lambda r, label=label: r["sop"][label], dom)
                pos = design.estimate(lambda r, label=label: r["sop"][label], posdom)
                for stat, v, s in [("totPOP", ind["total"] / 1e3, ind["se_total"] / 1e3),
                                   ("pctEXP", ind["mean"] * 100, ind["se_mean"] * 100),
                                   ("totEXP", tot["total"] / 1e6, tot["se_total"] / 1e6),
                                   ("meanEXP0", tot["mean"], tot["se_mean"]),
                                   ("meanEXP", pos["mean"], pos["se_mean"])]:
                    if rnd.random() < 0.5:
                        rv, rl, cv, cl = a, la, "sop", label
                    else:
                        rv, rl, cv, cl = "sop", label, a, la
                    rows.append({"stat_var": stat, "row_var": rv, "rowLevels": rl, "col_var": cv,
                                 "colLevels": cl, "value": repr(v), "se": repr(s), "sample_size": str(n_pos),
                                 "asterisk": "*" if v > 0 and s / v > 0.3 else ""})
    return rows


class DeriveTests(unittest.TestCase):
    def setUp(self):
        self.raw = synthetic(1)[0]

    def test_labels(self):
        r = dict(self.raw)
        r.update({"AGE22X": 70, "POVCAT22": 2, "RTHLTH53": -1, "RTHLTH42": 4, "MNHLTH53": 1, "EDUCYR": 12,
                  "EMPST53": -1, "EMPST42": 3, "INSCOV22": 1, "INSURC22": 5, "TOTPRV22": 10, "TOTTRI22": 5,
                  "TOTOFD22": 1, "TOTSTL22": 2, "TOTOSR22": 3, "TOTVA22": 4, "TOTWCP22": 5})
        d = mu.derive(r, YEAR)
        g = d["groups"]
        self.assertEqual(g["agegrps"], {"65+"})
        self.assertEqual(g["poverty"], {"Near-poor"})
        self.assertEqual(g["health"], {"Fair"})
        self.assertEqual(g["mnhlth"], {"Excellent"})
        self.assertEqual(g["education"], {"High school"})
        self.assertEqual(g["employed"], {"Not employed"})
        self.assertEqual(g["insurance"], {"Any private, all ages", "65+, Medicare and private"})
        self.assertEqual(d["sop"]["Private"], 15.0)
        self.assertEqual(d["sop"]["Other"], 15.0)

    def test_age_rules(self):
        r = dict(self.raw)
        r.update({"AGE22X": 15, "EDUCYR": 16, "EMPST53": -1, "EMPST42": -1, "EMPST31": -1})
        g = mu.derive(r, YEAR)["groups"]
        self.assertEqual(g["agegrps"], {"5-17", "Under 18"})
        self.assertEqual(g["education"], {"Inapplicable (age < 18)"})
        self.assertEqual(g["employed"], {"Inapplicable (age < 16)"})
        r.update({"AGE22X": 30, "EDUCYR": -1})
        g = mu.derive(r, YEAR)["groups"]
        self.assertEqual(g["education"], set())  # Missing is dropped: AHRQ publishes no Missing level
        self.assertEqual(g["employed"], set())
        self.assertEqual(mu.education_code(11, 40), 1)
        self.assertEqual(mu.education_code(13, 40), 3)
        self.assertEqual(mu.employed_code(1, 4, 4, 40), 1)

    def test_columns_cover_derive(self):
        cols = mu.columns(YEAR)
        self.assertEqual(len(cols), len(set(cols)))
        for c in ("POVCAT22", "EDUCYR", "TOTEXP22", "TOTWCP22", "INSURC22", "PERWT22F"):
            self.assertIn(c, cols)


class ReproduceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recs = [mu.derive(r, YEAR) for r in synthetic()]
        design = me.Design([dict(r) for r in cls.recs])
        cls.ref = reference(cls.recs, design)
        cls.rep = mu.reproduce(cls.recs, cls.ref)

    def test_every_cell_matches_single_domain_estimates(self):
        t = self.rep["totals"]["all"]
        self.assertGreater(t["rows"], 500)
        self.assertEqual(self.rep["mismatch_count"], 0, repr(self.rep["mismatches_first200"][:3]))
        self.assertEqual(t["value_ok"], t["compared"])
        self.assertEqual(t["se_ok"], t["compared"])
        self.assertEqual(t["n_ok"], t["n_checked"])
        self.assertGreater(self.rep["totals"]["sop"]["compared"], 100)

    def test_asterisk_bookkeeping(self):
        s = self.rep["asterisk_rule_rse_gt_0.30"]
        self.assertEqual(s["agree"], s["rows"])

    def test_suppressed_and_unknown_rows(self):
        extra = [dict(self.ref[0], value="", se=""),
                 {"stat_var": "totPOP", "row_var": "event", "rowLevels": "Dental visits", "col_var": "ind",
                  "colLevels": "Total", "value": "1", "se": "1", "sample_size": "1"},
                 {"stat_var": "medEXP", "row_var": "ind", "rowLevels": "Total", "col_var": "ind",
                  "colLevels": "Total", "value": "1", "se": "1", "sample_size": "1"}]
        rep = mu.reproduce(self.recs, extra)
        self.assertEqual(rep["totals"]["all"]["suppressed"], 1)
        self.assertEqual(rep["mismatch_count"], 0)
        self.assertEqual(rep["not_attempted"], {"totPOP|event|ind": 1, "medEXP|ind|ind": 1})

    def test_wrong_value_is_caught(self):
        bad = dict(self.ref[0])
        bad["value"] = repr(float(bad["value"]) * 1.001)
        rep = mu.reproduce(self.recs, [bad])
        self.assertEqual(rep["mismatch_count"], 1)

    def test_suppression_rule(self):
        self.assertTrue(mu.suppressed("totPOP", 100.0, 60.0, 500))
        self.assertFalse(mu.suppressed("totPOP", 100.0, 40.0, 500))
        self.assertTrue(mu.suppressed("meanEXP", 100.0, 10.0, 59))
        self.assertTrue(mu.suppressed("meanEXP", 100.0, 0.0, 500))
        self.assertFalse(mu.suppressed("pctEXP", 1.0, 0.6, 500))  # small-percentage exception
        self.assertTrue(mu.suppressed("pctEXP", 50.0, 26.0, 500))


if __name__ == "__main__":
    unittest.main()
