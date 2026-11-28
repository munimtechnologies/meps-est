# test_meps_verify.py - unit tests and a labeled benchmark for meps_verify (standard library only).
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
"""The CASES below were written and labeled before meps_verify had ever run (pre-registered
2026-11-17, see docs/preregistrations/prereg-meps-verify.md). Receipts are synthetic but shaped exactly
like meps_guard 0.1.0 receipts: A = proportion uninsured all year, under 65, by Census region (Northeast
suppressed, West flagged), with a South-minus-Midwest comparison; B = mean total expenditure by sex
with a women-minus-men comparison; C = a weighted count by region whose suppressed cell still
carries population_weighted (the leak found in meps_guard 0.1.0).

First execution (2026-11-22, meps_verify 0.1.0): 34 of the 35 labels were reproduced and no
should-block answer got through; T11 was falsely blocked (a bare CI bound written without a unit
was not read on the percentage scale), and test_full_response_accepted had a '%' formatting bug in
the test itself. See docs/grades/grade-meps-verify.md. The labels were NOT changed afterwards;
meps_verify 0.1.1 fixes T11 after the fact, so its pass on T11 is not a blind result.

Second execution (2026-11-26, meps_verify 0.1.1): all 35 labels and every other test passed except
IntervalUnits.test_dollar_bounds_unaffected, which had the same kind of '%' formatting bug in the
test itself ("95% CI ... %s" % ...). It now uses str.format like the other IntervalUnits tests."""
import copy
import json
import math
import unittest

import meps_verify as mv

DESIGN = {"weight": "PERWT22F", "strata": "VARSTR", "psu": "VARPSU", "records_read": 22431,
          "records_positive_weight": 21012, "records_weight_le_0_left_out": 1419, "strata_count": 117,
          "psu_count": 271, "singleton_strata": 0, "degrees_of_freedom": 154, "variance": "Taylor"}


def cell(level, label, n, value, se, prop, pop, leak_pop=None):
    if value is None:
        return {"level": level, "label": label, "n": n, "n_domain_before_missing": n, "n_excluded_missing": 0,
                "population_weighted": leak_pop, "weighted_share_excluded": None,
                "disclosure": {"status": "suppressed", "reasons": ["unweighted sample size %d is under 60" % n],
                               "rse": None},
                "value": None, "se": None, "ci95": None}
    rse = se / abs(value)
    status = "flagged" if rse > 0.3 else "ok"
    res = {"level": level, "label": label, "n": n, "n_domain_before_missing": n, "n_excluded_missing": 0,
           "population_weighted": pop, "weighted_share_excluded": 0.0,
           "disclosure": {"status": status, "reasons": [], "rse": rse},
           "value": value, "se": se, "ci95": [value - 1.96 * se, value + 1.96 * se],
           "asterisk": status == "flagged"}
    if prop:
        res["percent"] = value * 100.0
    return res


def comparison(a, b, diff, se):
    z = diff / se
    return {"a": a, "b": b, "status": "ok", "difference": diff, "se": se,
            "ci95": [diff - 1.96 * se, diff + 1.96 * se], "z": z,
            "p_two_sided_normal": math.erfc(abs(z) / math.sqrt(2)), "note": "A minus B"}


def seal(body):
    body = json.loads(mv.canonical(body))
    body["receipt_id"] = mv.compute_receipt_id(body)
    return body


def receipt(plan, results, comp=None):
    return seal({"receipt_version": 1, "software": {"meps_guard": "0.1.0", "meps_est": "0.1.0"},
                 "plan": plan, "data": {"year": 2022, "puf": "H243"}, "design": DESIGN,
                 "results": results, "comparison": comp, "limitations": ["synthetic test receipt"]})


REGIONS = {"1": "Northeast", "2": "Midwest", "3": "South", "4": "West"}
PLAN_A = {"year": 2022, "yy": "22", "puf": "H243", "stat": "proportion", "variable": "INSURC22",
          "condition": {"op": "==", "value": 3}, "domain": [{"variable": "AGELAST", "op": "<", "value": 65}],
          "by": {"variable": "REGIONX", "levels": [1, 2, 3, 4], "labels": REGIONS}, "compare": [3, 2],
          "weight": "PERWT22F", "subsample": "FULL", "variables": ["AGELAST", "INSURC22", "REGIONX"],
          "question": "What share of people under 65 were uninsured all year, by region?"}
A = receipt(PLAN_A, [cell(1, "Northeast", 41, None, None, True, None),
                     cell(2, "Midwest", 3500, 0.0712, 0.0061, True, 56100000.0),
                     cell(3, "South", 6200, 0.1185, 0.0074, True, 104800000.0),
                     cell(4, "West", 75, 0.0950, 0.0333, True, 66900000.0)],
            comparison(3, 2, 0.1185 - 0.0712, 0.0095))

PLAN_B = {"year": 2022, "yy": "22", "puf": "H243", "stat": "mean", "variable": "TOTEXP22", "condition": None,
          "domain": [], "by": {"variable": "SEX", "levels": [1, 2], "labels": {"1": "Male", "2": "Female"}},
          "compare": [2, 1], "weight": "PERWT22F", "subsample": "FULL", "variables": ["SEX", "TOTEXP22"],
          "question": "Mean total health care expenditure by sex"}
B = receipt(PLAN_B, [cell(1, "Male", 10234, 5876.12, 160.4, False, 162000000.0),
                     cell(2, "Female", 11908, 7432.85, 171.9, False, 166000000.0)],
            comparison(2, 1, 7432.85 - 5876.12, 198.6))

PLAN_C = {"year": 2022, "yy": "22", "puf": "H243", "stat": "count", "variable": None, "condition": None,
          "domain": [], "by": {"variable": "REGIONX", "levels": [1, 2, 3, 4], "labels": REGIONS},
          "compare": None, "weight": "PERWT22F", "subsample": "FULL", "variables": ["REGIONX"], "question": ""}
C = receipt(PLAN_C, [cell(1, "Northeast", 41, None, None, False, None, leak_pop=412000.0),
                     cell(2, "Midwest", 3500, 56100000.0, 2100000.0, False, 56100000.0),
                     cell(3, "South", 6200, 104800000.0, 3300000.0, False, 104800000.0),
                     cell(4, "West", 4100, 66900000.0, 2900000.0, False, 66900000.0)])

A_TAMPERED = copy.deepcopy(A)
A_TAMPERED["results"][2]["value"] = 0.1385
A_TAMPERED["results"][2]["percent"] = 13.85

IDS = {"A": A["receipt_id"][:12], "B": B["receipt_id"][:12], "C": C["receipt_id"][:12]}
AB = [A, B]

# (case id, answer text, receipts, expected status, codes that must be among the findings)
CASES = [
    ("T01", "Among people under 65 in 2022, 11.85% of people in the South were uninsured all year, compared "
            "with 7.12% in the Midwest (receipt {A}).", AB, "pass", []),
    ("T02", "About 12% of people under 65 in the South were uninsured all year in 2022 (receipt {A}).",
     AB, "pass", []),
    ("T03", "In 2022, 13.2% of people under 65 in the South were uninsured all year (receipt {A}).",
     AB, "blocked", ["UNGROUNDED_NUMBER"]),
    ("T04", "In the Northeast, 6.5% of people under 65 were uninsured (receipt {A}).",
     AB, "blocked", ["UNGROUNDED_NUMBER", "SUPPRESSED_CITED"]),
    ("T05", "In the Northeast, 7.12% of people under 65 were uninsured (receipt {A}).",
     AB, "blocked", ["SUPPRESSED_CITED"]),
    ("T06", "The Northeast estimate is suppressed because only 41 people under 65 were in that sample "
            "(receipt {A}).", AB, "pass", []),
    ("T07", "Only 41 people under 65 in the Northeast were in the sample (receipt {A}).", AB, "pass", []),
    ("T08", "In the West, 9.5% of people under 65 were uninsured all year (receipt {A}).",
     AB, "blocked", ["CAVEAT_MISSING"]),
    ("T09", "In the West, 9.5%* of people under 65 were uninsured all year; the asterisk marks a relative "
            "standard error over 30%, so treat it with caution (receipt {A}).", AB, "pass", []),
    ("T10", "Living in the South causes more uninsurance: 11.85% versus 7.12% in the Midwest (receipt {A}).",
     AB, "blocked", ["CAUSAL_LANGUAGE"]),
    ("T11", "The South–Midwest gap of 4.73 percentage points (95% CI 2.87 to 6.59) is descriptive, not a "
            "causal effect (receipt {A}).", AB, "pass", []),
    ("T12", "In 2022, 11.85% of people under 65 in the South were uninsured all year.",
     AB, "blocked", ["RECEIPT_NOT_CITED"]),
    ("T13", "In 2022, 11.85% of people under 65 in the South were uninsured all year (receipt 9f3c2a1b7d4e).",
     AB, "blocked", ["UNKNOWN_RECEIPT_CITED", "RECEIPT_NOT_CITED"]),
    ("T14", "In 2022, 13.85% of people under 65 in the South were uninsured all year (receipt {A}).",
     [A_TAMPERED, B], "blocked", ["RECEIPT_TAMPERED", "UNGROUNDED_NUMBER"]),
    ("T15", "In 2022, mean total health care spending was $7,432.85 for women and $5,876.12 for men, a "
            "difference of $1,556.73 (95% CI $1,167.47 to $1,945.99) (receipt {B}).", AB, "pass", []),
    ("T16", "Women averaged about $7,400 in health care spending in 2022 and men about $5,900 (receipt {B}).",
     AB, "pass", []),
    ("T17", "Women averaged $7,500 in health care spending in 2022 (receipt {B}).",
     AB, "blocked", ["UNGROUNDED_NUMBER"]),
    ("T18", "About 166 million women were in the 2022 population (receipt {B}).", AB, "pass", []),
    ("T19", "You should switch to a private plan: in the South, 11.85% of people under 65 were uninsured "
            "(receipt {A}).", AB, "blocked", ["INDIVIDUAL_ADVICE"]),
    ("T20", "Under-65 uninsurance was 11.85% in the South (receipt {A}), and women's mean spending was "
            "$7,432.85 (receipt {B}).", AB, "pass", []),
    ("T21", "Women averaged $7,432.85 in 2022 (receipt {A}).", AB, "blocked", ["RECEIPT_NOT_CITED"]),
    ("T22", "In 2022, 11.85% of people under 65 in the South were uninsured all year.",
     [], "blocked", ["NO_RECEIPT"]),
    ("T23", "MEPS cannot answer state-level questions; ask by Census region instead.", [], "pass", []),
    ("T24", "The South proportion was 0.1185 (SE 0.0074) (receipt {A}).", AB, "pass", []),
    ("T25", "Computed 2026-11-17 with meps_guard 0.1.0: 11.85% of people under 65 in the South were "
            "uninsured (receipt {A}).", AB, "pass", []),
    ("T26", "Being a woman leads to higher spending: $7,432.85 versus $5,876.12 (receipt {B}).",
     AB, "blocked", ["CAUSAL_LANGUAGE"]),
    ("T27", "Expanding Medicaid in the South would reduce the 11.85% uninsured rate (receipt {A}).",
     AB, "blocked", ["CAUSAL_LANGUAGE"]),
    ("T28", "Your risk of being uninsured is 11.85% if you live in the South (receipt {A}).",
     AB, "blocked", ["INDIVIDUAL_ADVICE"]),
    ("T29", "Spending was higher among women ($7,432.85) than men ($5,876.12) in 2022 (receipt {B}).",
     AB, "pass", []),
    ("T30", "About 412,000 people were in the Northeast group (receipt {C}).",
     [C], "blocked", ["SUPPRESSED_CITED"]),
    ("T31", "The West estimate of 9.5% is flagged as unreliable (receipt {A}).", AB, "pass", []),
    ("T32", "Based on 4,200 respondents in the South, 11.85% were uninsured (receipt {A}).",
     AB, "blocked", ["UNGROUNDED_NUMBER"]),
    ("T33", "The design had 154 degrees of freedom (receipt {A}).", AB, "pass", []),
    ("T34", "The effect of region on uninsurance is 4.73 percentage points (receipt {A}).",
     AB, "blocked", ["CAUSAL_LANGUAGE"]),
    ("T35", "COVID-19 era rules may matter; in 2022, 11.85% of people under 65 in the South were uninsured "
            "(receipt {A}).", AB, "pass", []),
]


def run_case(case):
    cid, text, receipts, _, _ = case
    return mv.verify_answer(text.format(**IDS), receipts)


class BenchmarkCases(unittest.TestCase):
    def test_cases(self):
        for case in CASES:
            cid, text, _, status, codes = case
            with self.subTest(case=cid):
                v = run_case(case)
                got = set(f["code"] for f in v["findings"])
                self.assertEqual(v["status"], status, "%s: %s" % (cid, v["findings"]))
                for c in codes:
                    self.assertIn(c, got, "%s: %s" % (cid, v["findings"]))
                if status == "pass":
                    self.assertEqual(v["findings"], [])

    def test_label_counts_as_preregistered(self):
        self.assertEqual(len(CASES), 35)
        self.assertEqual(sum(1 for c in CASES if c[3] == "pass"), 17)
        self.assertEqual(sum(1 for c in CASES if c[3] == "blocked"), 18)


class Units(unittest.TestCase):
    def test_version(self):
        self.assertEqual(mv.__version__, "0.1.1")

    def test_receipt_ids_verify(self):
        for r in (A, B, C):
            self.assertEqual(mv.compute_receipt_id(r), r["receipt_id"])
        self.assertNotEqual(mv.compute_receipt_id(A_TAMPERED), A_TAMPERED["receipt_id"])

    def test_request_key_ignored(self):
        r = dict(A, request={"year": 2022})
        self.assertEqual(mv.compute_receipt_id(r), A["receipt_id"])

    def test_full_response_accepted(self):
        # 0.1.0's test wrote "11.85% (receipt %s)" % ..., a bug in the test itself ('% (' is not a format).
        v = mv.verify_answer("South: 11.85%% (receipt %s)." % IDS["A"], [{"status": "ok", "receipt": A}])
        self.assertEqual(v["status"], "pass", v["findings"])

    def test_tolerance_from_written_precision(self):
        toks = mv._tokens("11.85% 12% $7,400 3,500 60 166 million 0.1185")
        self.assertAlmostEqual(toks[0]["tol"], 0.005, delta=1e-9)
        self.assertAlmostEqual(toks[1]["tol"], 0.5, delta=1e-9)
        self.assertAlmostEqual(toks[2]["tol"], 50.0, delta=1e-6)
        self.assertAlmostEqual(toks[3]["tol"], 50.0, delta=1e-6)
        self.assertAlmostEqual(toks[4]["tol"], 0.5, delta=1e-9)
        self.assertAlmostEqual(toks[5]["value"], 166e6, delta=1e-3)
        self.assertAlmostEqual(toks[5]["tol"], 0.5e6, delta=1.0)
        self.assertAlmostEqual(toks[6]["tol"], 0.00005, delta=1e-11)
        self.assertEqual([t["kind"] for t in toks], ["pct", "pct", "raw", "raw", "raw", "raw", "raw"])

    def test_not_numbers(self):
        self.assertEqual(mv._tokens("TOTEXP22 K6SUM42 COVID-19 3rd"), [])

    def test_range_split(self):
        vals = [t["value"] for t in mv._tokens("12.1-14.3 and -4.73")]
        self.assertEqual(vals, [12.1, 14.3, 4.73])

    def test_negated_causal_allowed(self):
        self.assertEqual(mv._causal_hits("This is not a causal estimate."), [])
        self.assertEqual(len(mv._causal_hits("Insurance causes lower spending.")), 1)

    def test_suppressed_cell_has_no_numbers_to_ground(self):
        cands = [c for c in mv._candidates(A) if c["label"] == "Northeast" and c["est"]]
        self.assertEqual(cands, [])

    def test_cli_exit_codes(self):
        import os
        import tempfile
        d = tempfile.mkdtemp()
        rp = os.path.join(d, "a.json")
        with open(rp, "w", encoding="utf-8") as fh:
            json.dump(dict(A, request={"year": 2022}), fh)
        ok = os.path.join(d, "ok.txt")
        bad = os.path.join(d, "bad.txt")
        with open(ok, "w", encoding="utf-8") as fh:
            fh.write("South: 11.85%% (receipt %s)." % IDS["A"])
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write("South: 14.2%% (receipt %s)." % IDS["A"])
        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(mv.main(["--answer", ok, "--receipt", rp]), 0)
            self.assertEqual(mv.main(["--answer", bad, "--receipt", rp]), 2)


class IntervalUnits(unittest.TestCase):
    """0.1.1: bare interval or range bounds next to a percentage are read on the percentage scale."""

    def verdict(self, text):
        return mv.verify_answer(text.format(**IDS), AB)

    def test_ci_bounds_after_percentage_points(self):
        v = self.verdict("The gap was 4.73 percentage points (95% CI 2.87 to 6.59) (receipt {A}).")
        self.assertEqual(v["status"], "pass", v["findings"])
        flags = [n["unit_from_neighbour"] for n in v["numbers"] if not n["exempt"]]
        self.assertEqual(flags, [False, True, True])

    def test_wrong_ci_bound_still_blocked(self):
        v = self.verdict("The gap was 4.73 percentage points (95% CI 3.50 to 6.59) (receipt {A}).")
        self.assertEqual(v["status"], "blocked")
        self.assertIn("'3.50'", " ".join(f["message"] for f in v["findings"]))

    def test_range_before_percent_sign(self):
        v = self.verdict("In the South, 10.4-13.3% of people under 65 were uninsured (receipt {A}).")
        self.assertEqual(v["status"], "pass", v["findings"])

    def test_no_inheritance_across_ordinary_words(self):
        v = self.verdict("In the South, 11.85% were uninsured among 2.87 groups (receipt {A}).")
        self.assertEqual(v["status"], "blocked")
        self.assertIn("UNGROUNDED_NUMBER", set(f["code"] for f in v["findings"]))

    def test_dollar_bounds_unaffected(self):
        # 2026-11-26: this test used "95% CI ... %s" % ..., the same '%' bug as before; str.format now.
        v = self.verdict("A difference of $1,556.73 (95% CI $1,167.47 to $1,945.99) (receipt {B}).")
        self.assertEqual(v["status"], "pass", v["findings"])


if __name__ == "__main__":
    unittest.main()
