# test_validate_use22.py - online validation: meps_use against AHRQ's official 2022 MEPS-HC use-and-expenditure table.
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
"""Pre-registered check meps-use22 (docs/preregistrations/prereg-meps-use22.md, written 2026-12-02 before
meps_use had run on real data). Downloads the 2022 full-year consolidated file (HC-243) from
meps.ahrq.gov and AHRQ's official table CSV (github.com/HHS-AHRQ/MEPS-summary-tables,
formatted_tables/hc_use/DY2022.csv), recomputes every person-level cell meps_use can define and
compares value (relative 1e-8), SE (relative 1e-6) and sample size (exact). Each test is one
pre-registered prediction.

Needs network. Set MEPS_OFFLINE=1 to skip. Downloads are cached in MEPS_CACHE (default: a
meps-est-cache folder in the system temp directory)."""
import contextlib
import io
import json
import os
import tempfile
import time
import unittest

import meps_est as me
import meps_tables as mt
import meps_use as mu

BASE = "https://meps.ahrq.gov/mepsweb"
DAT = BASE + "/data_files/pufs/h243/h243dat.zip"
SU = BASE + "/data_stats/download_data/pufs/h243/h243su.txt"
CSV = "https://raw.githubusercontent.com/HHS-AHRQ/MEPS-summary-tables/main/formatted_tables/hc_use/DY2022.csv"
CACHE = os.environ.get("MEPS_CACHE") or os.path.join(tempfile.gettempdir(), "meps-est-cache")


def load(year=2022):
    """Download (cached), read and compare. Returns (report, missing_columns, seconds)."""
    dest = os.path.join(CACHE, "2022")
    ref_dir = os.path.join(CACHE, "hc_use-2022")  # its own folder: hc_ins uses the same file name
    with contextlib.redirect_stdout(io.StringIO()):
        me._fetch([DAT, SU], dest)
        me._fetch([CSV], ref_dir)
    with open(os.path.join(dest, "h243su.txt"), encoding="latin-1") as fh:
        layout = me.parse_layout(fh.read())
    want = mu.columns(year)
    missing = [c for c in want if c not in layout]
    t0 = time.time()
    raw = list(me.read_records(os.path.join(dest, "h243dat.zip"), layout, [c for c in want if c in layout]))
    recs = [mu.derive(r, year) for r in raw]
    ref = mt.read_reference(os.path.join(ref_dir, "DY2022.csv"))
    rep = mu.reproduce(recs, ref)
    rep["records_in_file"] = len(raw)
    return rep, missing, time.time() - t0


def short(m):
    return "L{line} {stat} {row_var}={row}|{col_var}={col} v {ours_value}/{ref_value} se {ours_se}/{ref_se} n {ours_n}/{ref_n}".format(**m)


@unittest.skipIf(os.environ.get("MEPS_OFFLINE") == "1", "MEPS_OFFLINE=1")
class AhrqUseTable2022(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rep, cls.missing, cls.seconds = load()
        cls.summary = "design {D}; totals {T}; mismatches {M}; cells {C}; {S:.0f} s".format(
            D=json.dumps(cls.rep["design"], sort_keys=True), T=json.dumps(cls.rep["totals"], sort_keys=True),
            M=cls.rep["mismatch_count"], C=cls.rep["cells_computed"], S=cls.seconds)

    def mm(self, part=None, k=3):
        ms = [m for m in self.rep["mismatches_first200"] if part is None or m["part"] == part]
        return " | ".join(short(m) for m in ms[:k])

    def test_G1_layout_has_all_columns(self):
        self.assertEqual(self.missing, [], "G1: columns not in layout")

    def test_P1_national_cells(self):
        lines = [m for m in self.rep["mismatches_first200"]
                 if m["row_var"] == "ind" and m["col_var"] == "ind"]
        g = [self.rep["groups"].get("demo|" + s, {}) for s in mu.STATS]
        self.assertTrue(all(x.get("rows", 0) > 0 for x in g), "P1: a statistic has no demographic rows")
        self.assertEqual(lines, [], "P1: " + " | ".join(short(m) for m in lines))

    def share(self, part, num, den, floor, name):
        t = self.rep["totals"][part]
        self.assertGreater(t[den], 0, "{N}: nothing compared; {S}".format(N=name, S=self.summary))
        self.assertGreaterEqual(t[num] / t[den], floor, "{N}: {A} of {B}. {S}. first: {F}".format(
            N=name, A=t[num], B=t[den], S=self.summary, F=self.mm(part)))

    def test_P2_demographic_values(self):
        self.share("demo", "value_ok", "compared", 0.99, "P2")

    def test_P3_demographic_standard_errors(self):
        self.share("demo", "se_ok", "compared", 0.99, "P3")

    def test_P4_demographic_sample_sizes(self):
        self.share("demo", "n_ok", "n_checked", 0.99, "P4")

    def test_P5_sop(self):
        self.share("sop", "value_ok", "compared", 0.95, "P5 value")
        self.share("sop", "se_ok", "compared", 0.95, "P5 se")
        self.share("sop", "n_ok", "n_checked", 0.95, "P5 n")

    def test_P6_suppression_rule(self):
        s = self.rep["suppression_rule"]
        self.assertGreater(s["rows"], 0)
        self.assertGreaterEqual(s["agree"] / s["rows"], 0.95, "P6: {A} of {B} agree; first {F}".format(
            A=s["agree"], B=s["rows"], F=json.dumps(s["disagree_first50"][:2])))

    def test_P7_asterisk_rule(self):
        s = self.rep["asterisk_rule_rse_gt_0.30"]
        self.assertGreater(s["rows"], 0)
        self.assertGreaterEqual(s["agree"] / s["rows"], 0.95, "P7: {A} of {B} agree; first {F}".format(
            A=s["agree"], B=s["rows"], F=json.dumps(s["disagree_first50"][:2])))

    def test_P8_time(self):
        self.assertLess(self.seconds, 600.0, "P8: {S:.0f} s".format(S=self.seconds))

    def test_C1_no_missing_cells(self):
        t = self.rep["totals"]["all"]
        self.assertEqual(t["missing"], 0, "C1: {M} rows without a computed cell; first {F}".format(
            M=t["missing"], F=self.mm()))


if __name__ == "__main__":
    unittest.main()
