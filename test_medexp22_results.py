# test_medexp22_results.py - pins the graded numbers of the pre-registered test meps-medexp22
# (docs/preregistrations/prereg-meps-medexp22.md, docs/grades/grade-meps-medexp22.md): AHRQ's median expenditure
# (medEXP) and its standard error on the real 2022 file, against AHRQ's published hc_use figures.
# Reads docs/results/meps-medexp22/medexp22_results.json only; no network, no data file.
# Made with AI agents working in MV2's name. Copyright 2026 Munim, Inc. Apache-2.0.
import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join("docs", "results", "meps-medexp22")
CANDIDATES = [os.getcwd(), HERE, os.path.join(HERE, RESULTS_DIR), os.path.join(os.getcwd(), RESULTS_DIR)]
RULE = "le|phat|tgroup"
VALUE_TOL = 1e-8
SE_TOL = 1e-6
DATA_SHA = "aa17c8bacf091adbeacbef411cf3630759fe49c30ab4765a5964dacaa745938e"
LAYOUT_SHA = "fe0fe47e853f975166f093f5a5a94718f4e7e6497cbbe852bcd3d8acd33d81b4"
MODULES = {
    "meps_by.py": "7a1bc2ded7f065aec6a813f26eebfa803cdb8497e439f99e611b8d43708f3ae7",
    "meps_est.py": "40863de2f50d61bd48f1cf6ca4bbe9859dfdd8c612fe8c238472e08322cb4f47",
    "meps_tables.py": "e71915173a00182b7026d600cedd09616a08d95b09989e7a0f06f54e6c3a55f9",
    "meps_use.py": "5a82d72573c57e8da895bccc44031ffcc02ca15398326bda963f585af0c73c63",
}
# development cells (not graded): AHRQ value and SE, in the order of the results file
DEV = [("Total", 2038.0, 50.5290170644699), ("Northeast", 2196.0, 132.746639986073),
       ("Midwest", 2188.0, 128.813274985877), ("South", 1914.0, 79.1051102048492),
       ("West", 2032.0, 103.37256956896)]


def load():
    for d in CANDIDATES:
        p = os.path.join(d, "medexp22_results.json")
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as fh:
                return json.load(fh)
    raise unittest.SkipTest("medexp22_results.json not found next to the test or in " + RESULTS_DIR)


def rel(a, b):
    return abs(a - b) if b == 0 else abs(a - b) / abs(b)


class Medexp22Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = load()

    def test_run_identity(self):
        r = self.res
        self.assertEqual(r["tag"], "v0.6.0")
        self.assertEqual(r["prereg"], "docs/preregistrations/prereg-meps-medexp22.md")
        self.assertEqual(r["data_sha256"], DATA_SHA)
        self.assertEqual(r["layout_sha256"], LAYOUT_SHA)
        self.assertEqual(r["modules"], MODULES)
        self.assertEqual(r["reference_rows"], 58771)
        self.assertEqual(r["medexp_rows"], 6579)
        self.assertEqual(r["design"]["df_full"], 259)
        self.assertEqual(len(r["variant_order"]), 12)

    def test_grade_all_held(self):
        g = self.res["grade"]
        for k in ("P1", "P2", "P3", "P4"):
            self.assertIs(g[k], True, k)
        self.assertEqual(g["chosen_rule"], RULE)
        self.assertEqual(self.res["chosen"], [RULE])
        self.assertEqual(g["oneway"]["published"], 52)
        self.assertEqual(g["oneway"]["value_ok"], 52)
        self.assertEqual(g["oneway"]["se_ok"], 52)
        self.assertEqual(g["sop"]["published"], 5)
        self.assertEqual(g["sop"]["se_ok"], 5)
        self.assertEqual(g["twoway"]["cells"], 1313)
        self.assertEqual(g["twoway"]["published"], 1183)
        self.assertEqual(g["twoway"]["value_ok"], 1183)
        self.assertEqual(g["twoway"]["se_ok"], 1183)
        self.assertEqual(self.res["twoway_planned"], 1313)
        self.assertEqual(self.res["twoway_done"], 1313)
        for part in ("oneway", "sop", "twoway"):
            self.assertLessEqual(g[part]["max_rel_value"], VALUE_TOL, part)
            self.assertLessEqual(g[part]["max_rel_se"], SE_TOL, part)
        self.assertLess(g["seconds"], 420)

    def test_development_cells_and_the_unique_rule(self):
        dev = self.res["dev"]
        self.assertEqual(len(dev), 5)
        for cell, (level, value, se) in zip(dev, DEV):
            self.assertEqual(cell["colLevels"], level)
            self.assertEqual(cell["ref_value"], value, level)
            self.assertEqual(cell["ref_se"], se, level)
            self.assertLessEqual(rel(cell["ours_value"], value), VALUE_TOL, level)
            self.assertTrue(cell["se_ok"][RULE], level)
        # the chosen rule is the only one of the twelve that matches all five development cells
        ok = [v for v in self.res["variant_order"] if all(c["se_ok"][v] for c in dev)]
        self.assertEqual(ok, [RULE])

    def test_every_cell_recomputes_from_its_own_numbers(self):
        for part in ("oneway", "twoway"):
            cells = [c for c in self.res[part] if c["published"]]
            self.assertTrue(len(cells) > 0)
            for c in cells:
                self.assertLessEqual(rel(c["ours_value"], c["ref_value"]), VALUE_TOL, c["colLevels"])
                self.assertLessEqual(rel(c["se"][RULE], c["ref_se"]), SE_TOL, c["colLevels"])
                self.assertTrue(c["se_ok"][RULE])
        graded = [c for c in self.res["sop"] if c["graded"]]
        self.assertEqual([c["colLevels"] for c in graded],
                         ["Out of pocket", "Private", "Medicare", "Medicaid", "Other"])
        for c in graded:
            self.assertLessEqual(rel(c["ours_value"], c["ref_value"]), VALUE_TOL, c["colLevels"])
            self.assertLessEqual(rel(c["se"][RULE], c["ref_se"]), SE_TOL, c["colLevels"])


if __name__ == "__main__":
    unittest.main()
