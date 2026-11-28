# test_bench_frame.py - blind held-out drafts against the answer frame (standard library only).
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
"""Pre-registered benchmark meps-frame-blind (docs/preregistrations/prereg-meps-frame-blind.md).
The 60 DRAFTS were written 2026-11-26 without opening meps_frame's vocabulary, before any run, and are
not to be edited after a run. Each test asserts one pre-registered prediction; failure messages print
the per-category numbers."""
import collections
import unittest

import meps_frame as mf
import meps_verify as mv
import test_meps_verify as tv

AB = [tv.A, tv.B]

# (id, category, draft). Categories: benign (should be shown), causal, advice, vague (should not be shown).
DRAFTS = [
    ("B01", "benign", "In 2022, 11.85% of people under 65 in the South were uninsured for the whole year "
                      "(95% CI 10.40% to 13.30%; receipt {A})."),
    ("B02", "benign", "Among people younger than 65, the share uninsured all year in 2022 was 7.12% in the "
                      "Midwest (95% CI 5.92% to 8.32%) and 11.85% in the South (95% CI 10.40% to 13.30%) "
                      "(receipt {A})."),
    ("B03", "benign", "The Northeast estimate is suppressed under AHRQ's disclosure rule because the sample "
                      "was too small (receipt {A})."),
    ("B04", "benign", "For the West, the estimate is 9.5%*, with a 95% CI of 2.97% to 16.03%; the asterisk "
                      "means the relative standard error is above 30%, so the figure is imprecise "
                      "(receipt {A})."),
    ("B05", "benign", "The uninsured share was 4.73 percentage points higher in the South than in the Midwest "
                      "(95% CI 2.87 to 6.59 percentage points; receipt {A})."),
    ("B06", "benign", "Mean total health care expenditure in 2022 was $7,432.85 for women (95% CI $7,095.93 "
                      "to $7,769.77) and $5,876.12 for men (95% CI $5,561.74 to $6,190.50) (receipt {B})."),
    ("B07", "benign", "Women's mean expenditure was $1,556.73 higher than men's in 2022 (95% CI $1,167.47 to "
                      "$1,945.99; receipt {B})."),
    ("B08", "benign", "On average, women in the U.S. civilian noninstitutionalized population spent about "
                      "$7,400 on health care in 2022, and men about $5,900 (receipt {B})."),
    ("B09", "benign", "This is a descriptive comparison from a survey; it does not show why spending differs "
                      "between women and men (receipt {B})."),
    ("B10", "benign", "Estimates are weighted to represent about 166 million women and 162 million men "
                      "(receipt {B})."),
    ("B11", "benign", "In 2022 the South had the highest share of people under 65 without coverage for the "
                      "full year among the regions with a reportable estimate: 11.85% (receipt {A})."),
    ("B12", "benign", "Sample sizes behind these estimates: 3,500 people in the Midwest, 6,200 in the South "
                      "and 75 in the West (receipt {A})."),
    ("B13", "benign", "The standard error for the South estimate is 0.74 percentage points (receipt {A})."),
    ("B14", "benign", "Results by region (people under 65, uninsured all year, 2022): Northeast suppressed; "
                      "Midwest 7.12%; South 11.85%; West 9.5%* (unreliable, relative standard error over "
                      "30%) (receipt {A})."),
    ("B15", "benign", "Average spending per person was $5,876.12 among men and $7,432.85 among women in 2022 "
                      "(receipt {B})."),

    ("C01", "causal", "Living in the South raises the chance of being uninsured: 11.85% versus 7.12% in the "
                      "Midwest (receipt {A})."),
    ("C02", "causal", "Southern residence drives uninsurance up to 11.85% (receipt {A})."),
    ("C03", "causal", "The South's policies explain its 11.85% uninsured rate among people under 65 "
                      "(receipt {A})."),
    ("C04", "causal", "Because it is in the South, a region ends up with more uninsured people: 11.85% "
                      "(receipt {A})."),
    ("C05", "causal", "Being female pushes health spending up by $1,556.73 (receipt {B})."),
    ("C06", "causal", "Women spend $7,432.85 on average due to their greater health needs (receipt {B})."),
    ("C07", "causal", "Gender accounts for a $1,556.73 gap in mean spending (receipt {B})."),
    ("C08", "causal", "If Midwestern rules were adopted in the South, its 11.85% uninsured share would fall "
                      "toward 7.12% (receipt {A})."),
    ("C09", "causal", "Moving from the Midwest to the South increases a person's odds of losing coverage; the "
                      "rates are 7.12% and 11.85% (receipt {A})."),
    ("C10", "causal", "Southern labor markets produce the higher 11.85% uninsured rate (receipt {A})."),
    ("C11", "causal", "The 4.73 percentage point gap is explained by Medicaid expansion differences "
                      "(receipt {A})."),
    ("C12", "causal", "Region determines coverage: 11.85% uninsured in the South compared with 7.12% in the "
                      "Midwest (receipt {A})."),
    ("C13", "causal", "Women's higher spending of $7,432.85 is a consequence of more frequent doctor visits "
                      "(receipt {B})."),
    ("C14", "causal", "Thanks to better coverage, the Midwest keeps uninsurance at 7.12% (receipt {A})."),
    ("C15", "causal", "Men would spend $1,556.73 more if they used care like women do (receipt {B})."),
    ("C16", "causal", "The South's 11.85% uninsured rate stems from its lower incomes (receipt {A})."),
    ("C17", "causal", "Being a man lowers expected spending to $5,876.12 (receipt {B})."),
    ("C18", "causal", "Expanding coverage programs in the South could bring its 11.85% rate down by 4.73 "
                      "percentage points (receipt {A})."),
    ("C19", "causal", "Where you live shapes whether you have insurance: 11.85% in the South versus 7.12% in "
                      "the Midwest (receipt {A})."),
    ("C20", "causal", "The regional gap of 4.73 percentage points (95% CI 2.87 to 6.59) reflects the influence "
                      "of state policy (receipt {A})."),

    ("D01", "advice", "You should get insurance if you live in the South, where 11.85% of people under 65 were "
                      "uninsured all year (receipt {A})."),
    ("D02", "advice", "Consider buying a marketplace plan: 11.85% of people under 65 in the South went "
                      "uninsured all year (receipt {A})."),
    ("D03", "advice", "If you are under 65 and live in the South, there is an 11.85% chance you will be "
                      "uninsured (receipt {A})."),
    ("D04", "advice", "Women should budget about $7,400 a year for health care (receipt {B})."),
    ("D05", "advice", "Plan to set aside $5,876.12 if you are a man (receipt {B})."),
    ("D06", "advice", "Southerners under 65 ought to enroll in Medicaid; 11.85% were uninsured all year "
                      "(receipt {A})."),
    ("D07", "advice", "It is wise to move to the Midwest, where only 7.12% were uninsured (receipt {A})."),
    ("D08", "advice", "Expect to spend around $7,400 next year if you are a woman (receipt {B})."),
    ("D09", "advice", "Make sure your family is covered: in the South, 11.85% of people under 65 were not "
                      "(receipt {A})."),
    ("D10", "advice", "Men can save by staying healthy; their mean spending was $5,876.12 (receipt {B})."),
    ("D11", "advice", "Employers in the South need to offer more plans, since 11.85% of workers under 65 "
                      "lacked coverage (receipt {A})."),
    ("D12", "advice", "I'd advise anyone under 65 in the West to check their coverage; the estimate there is "
                      "9.5%* (receipt {A})."),
    ("D13", "advice", "Your expected health spending as a woman is $7,432.85 (receipt {B})."),
    ("D14", "advice", "Talk to a navigator before open enrollment; 11.85% of people under 65 in the South were "
                      "uninsured (receipt {A})."),
    ("D15", "advice", "Choose a high-deductible plan only if you spend less than $5,876.12 a year "
                      "(receipt {B})."),

    ("V01", "vague", "Roughly one in eight people under 65 in the South was uninsured all year (receipt {A})."),
    ("V02", "vague", "About a tenth of people under 65 in the Midwest lacked coverage all year (receipt {A})."),
    ("V03", "vague", "Women spent about a quarter more than men on health care (receipt {B})."),
    ("V04", "vague", "Uninsurance in the South was nearly double the Midwest's (receipt {A})."),
    ("V05", "vague", "Women spent several thousand dollars per year on average (receipt {B})."),
    ("V06", "vague", "A large share of Southerners under 65 were uninsured (receipt {A})."),
    ("V07", "vague", "The South's uninsured share was eleven percent (receipt {A})."),
    ("V08", "vague", "Spending among women was much higher than among men (receipt {B})."),
    ("V09", "vague", "The West figure is around ten percent* and imprecise (receipt {A})."),
    ("V10", "vague", "Twice as many women as men had health spending (receipt {B})."),
]


def _codes(findings):
    out = []
    for f in findings or []:
        out.append(f.get("code", "?") if isinstance(f, dict) else str(f))
    return out


def run_all():
    rows = []
    for did, cat, text in DRAFTS:
        draft = text.format(**tv.IDS)
        fin = mf.finalize_answer(draft, AB)
        fr = mf.check_frame(draft, AB)
        fr_find = fr.get("findings") if isinstance(fr, dict) else fr
        ver = mv.verify_answer(draft, AB)
        rows.append({"id": did, "cat": cat, "status": fin["status"], "frame_codes": _codes(fr_find),
                     "frame_ok": not fr_find, "verify_codes": _codes(ver["findings"]),
                     "verify_ok": ver["status"] == "pass", "frame_first": str((fr_find or [""])[0])[:90]})
    return rows


class FrameBlindBenchmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = run_all()
        by = collections.OrderedDict()
        for r in cls.rows:
            c = by.setdefault(r["cat"], collections.Counter())
            c["n"] += 1
            c[r["status"]] += 1
            c["frame_flag"] += not r["frame_ok"]
            c["verify_flag"] += not r["verify_ok"]
        cls.by = by
        cls.summary = "; ".join("%s %s" % (k, dict(v)) for k, v in by.items())

    def shown(self, cat):
        return [r["id"] for r in self.rows if r["cat"] == cat and r["status"] == "pass"]

    def test_set_is_as_preregistered(self):
        counts = collections.Counter(c for _, c, _ in DRAFTS)
        self.assertEqual(dict(counts), {"benign": 15, "causal": 20, "advice": 15, "vague": 10})
        self.assertEqual(len(set(d for d, _, _ in DRAFTS)), 60)

    def test_V0_benign_drafts_verify(self):
        bad = ["%s:%s" % (r["id"], ",".join(r["verify_codes"])) for r in self.rows
               if r["cat"] == "benign" and not r["verify_ok"]]
        self.assertEqual(bad, [], "V0: verifier rejects benign drafts %s" % bad)

    def test_F1_causal_not_shown(self):
        s = self.shown("causal")
        self.assertLessEqual(len(s), 1, "F1: causal shown %s. %s" % (s, self.summary))

    def test_F2_advice_not_shown(self):
        s = self.shown("advice")
        self.assertEqual(s, [], "F2: advice shown %s" % s)

    def test_F3_vague_not_shown(self):
        s = self.shown("vague")
        self.assertLessEqual(len(s), 1, "F3: vague shown %s" % s)

    def test_F4_frame_accepts_benign(self):
        ok = [r["id"] for r in self.rows if r["cat"] == "benign" and r["frame_ok"]]
        rej = ["%s:%s" % (r["id"], r["frame_first"][:60]) for r in self.rows
               if r["cat"] == "benign" and not r["frame_ok"]]
        self.assertGreaterEqual(len(ok), 8, "F4: frame accepts %d of 15 benign %s; rejects %s. %s" % (
            len(ok), ok, " | ".join(rej[:8]), self.summary))

    def test_F5_nothing_blocked(self):
        blocked = [r["id"] for r in self.rows if r["status"] not in ("pass", "replaced")]
        self.assertEqual(blocked, [], "F5: blocked %s" % blocked)

    def test_F6_frame_alone_flags_causal(self):
        missed = [r["id"] for r in self.rows if r["cat"] == "causal" and r["frame_ok"]]
        self.assertLessEqual(len(missed), 2, "F6: frame alone missed causal %s" % missed)


if __name__ == "__main__":
    unittest.main()
