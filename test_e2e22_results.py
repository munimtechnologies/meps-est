# test_e2e22_results.py - pins the graded numbers of the pre-registered test meps-e2e22
# (docs/preregistrations/prereg-meps-e2e22.md, docs/grades/grade-meps-e2e22.md): the released MCP server
# at v0.6.0, driven over stdio on AHRQ's real 2022 file, against AHRQ's published hc_use figures.
# Reads docs/results/meps-e2e22/ only; no network, no data file.
# Made with AI agents working in MV2's name. Copyright 2026 Munim, Inc. Apache-2.0.
import hashlib
import json
import os
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS_DIR = os.path.join("docs", "results", "meps-e2e22")
CANDIDATES = [os.getcwd(), HERE, os.path.join(HERE, RESULTS_DIR), os.path.join(os.getcwd(), RESULTS_DIR)]
VALUE_TOL = 1e-8
SE_TOL = 1e-6

# request, level, stat, AHRQ value (published scale), AHRQ SE, AHRQ n or None when not comparable
CELLS = [
    ("E1", None, "totPOP", 333053.24283730204, 11864.4466640428, 21747),
    ("E2", None, "pctEXP", 84.7741892851492, 0.529043850206503, 21747),
    ("E3", None, "totEXP", 2252999.57683988, 97516.937456013, 21747),
    ("E4", None, "meanEXP0", 6764.68290068709, 177.709768275199, 21747),
    ("E5", None, "meanEXP", 7979.64918064056, 205.425129581013, None),
    ("E6", 1, "meanEXP0", 7933.81556848705, 689.308780250119, 3397),
    ("E6", 2, "meanEXP0", 7041.47014350681, 316.405874448824, 4385),
    ("E6", 3, "meanEXP0", 6337.79920654708, 212.834107472832, 8398),
    ("E6", 4, "meanEXP0", 6378.34608326067, 372.905899303732, 5567),
    ("E7", None, "meanEXP0", 920.664924239619, 33.7685229633282, None),
    ("E8", None, "pctEXP", 20.138183269992798, 0.5947669242189869, None),
    ("E9", None, "meanEXP0", 13524.212968257, 496.982097318889, 5322),
    ("E10", None, "totPOP", 168722.11087005498, 6062.88567698594, 11487),
]
REFUSALS = {"R1": "GEO_BELOW_REGION", "R2": "UNSUPPORTED_STAT", "R3": "RECORD_LEVEL"}
DATA_SHA = "aa17c8bacf091adbeacbef411cf3630759fe49c30ab4765a5964dacaa745938e"
LAYOUT_SHA = "fe0fe47e853f975166f093f5a5a94718f4e7e6497cbbe852bcd3d8acd33d81b4"
MODULES = {
    "meps_est.py": "40863de2f50d61bd48f1cf6ca4bbe9859dfdd8c612fe8c238472e08322cb4f47",
    "meps_frame.py": "c6203822324ff27a9d3b29b30c6a8152450048510745f780d9a8e87eddb6b465",
    "meps_guard.py": "1fb07e9abd469cbad7e050289fe207444f9e3d53cb899d08cc28b9fa9ffae965",
    "meps_mcp.py": "f2c808543f59c7b69bcdcae1e3bb0b0063b980706d57c93b57dee51764ef5e4e",
    "meps_verify.py": "990c32ce8fc7f81dec4ac81ac4a4c4a7ebc953f1416c6ff308e9edcf3579a5ff",
}


def find(name):
    for d in CANDIDATES:
        for p in (os.path.join(d, name), os.path.join(d, "receipts", name)):
            if os.path.isfile(p):
                return p
    return None


def load(name):
    path = find(name)
    if path is None:
        raise unittest.SkipTest("{N} not found next to the test or in {D}".format(N=name, D=RESULTS_DIR))
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def rel(a, b):
    return abs(a - b) if b == 0 else abs(a - b) / abs(b)


def receipt_body_id(receipt, drop=("receipt_id",)):
    # The id is the SHA-256 of the canonical receipt without its id. The MCP server also writes the raw tool
    # arguments into the receipt FILE under "request" (not part of the hashed receipt), so for a file pass
    # drop=("receipt_id", "request"); the receipts inside the JSON-RPC transcript need no extra drop.
    body = {k: v for k, v in receipt.items() if k not in drop}
    text = json.dumps(body, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class E2E22Results(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = load("e2e22_results.json")

    def test_run_identity(self):
        r = self.res
        self.assertEqual(r["tag"], "v0.6.0")
        self.assertEqual(r["prereg"], "docs/preregistrations/prereg-meps-e2e22.md")
        self.assertEqual(r["data_sha256"], DATA_SHA)
        self.assertEqual(r["layout_sha256"], LAYOUT_SHA)
        self.assertEqual(r["modules"], MODULES)
        self.assertEqual(r["reference_rows"], 58771)

    def test_grade_all_true(self):
        g = self.res["grade"]
        for key in ("P1", "P2", "P3", "P4", "P5"):
            self.assertIs(g[key], True, key)
        self.assertEqual(g["P1_cells_pass"], 13)
        self.assertEqual(g["P1_n_cells_ok"], 10)
        self.assertLess(g["seconds"], 600)

    def test_p1_cells_pinned(self):
        cells = self.res["cells"]
        self.assertEqual(len(cells), 13)
        for req, level, stat, value, se, n in CELLS:
            c = next(c for c in cells if c["request"] == req and c["level"] == level)
            self.assertEqual(c["stat"], stat, req)
            self.assertEqual(c["status"], "ok", req)
            self.assertEqual(c["ref_distinct"], 1, req)
            self.assertEqual(c["ref_value"], value, req)
            self.assertEqual(c["ref_se"], se, req)
            self.assertLessEqual(rel(c["ours_value"], value), VALUE_TOL, req)
            self.assertLessEqual(rel(c["ours_se"], se), SE_TOL, req)
            if n is None:
                self.assertFalse(c["compare_n"], req)
            else:
                self.assertTrue(c["compare_n"], req)
                self.assertEqual(c["ours_n"], n, req)
                self.assertEqual(int(c["ref_n"]), n, req)
            self.assertTrue(c["pass"], req)

    def test_p2_refusals(self):
        refs = self.res["refusals"]
        self.assertEqual(len(refs), 3)
        for r in refs:
            self.assertEqual(r["status"], "refused", r["request"])
            self.assertIn(REFUSALS[r["request"]], r["codes"], r["request"])
            self.assertFalse(r["has_results"], r["request"])
            self.assertTrue(r["pass"], r["request"])

    def test_p3_receipts(self):
        recs = self.res["receipts"]
        self.assertEqual(len(recs), 10)
        self.assertEqual(sorted(r["request"] for r in recs), sorted("E{K}".format(K=k) for k in range(1, 11)))
        found = 0
        for r in recs:
            self.assertTrue(r["data_sha_ok"] and r["layout_sha_ok"] and r["id_ok"], r["request"])
            path = find(r["receipt_id"] + ".json")
            if path is None:
                continue
            found += 1
            with open(path, encoding="utf-8") as fh:
                receipt = json.load(fh)
            self.assertEqual(receipt["receipt_id"], r["receipt_id"], r["request"])
            self.assertEqual(receipt_body_id(receipt, drop=("receipt_id", "request")), r["receipt_id"], r["request"])
            self.assertEqual(receipt["data"]["data_sha256"], DATA_SHA, r["request"])
            self.assertEqual(receipt["data"]["layout_sha256"], LAYOUT_SHA, r["request"])
            self.assertEqual(receipt["design"]["weight"], "PERWT22F", r["request"])
            self.assertEqual(receipt["design"]["degrees_of_freedom"], 259, r["request"])
        self.assertIn(found, (0, 10), "receipt files present: {F} of 10".format(F=found))

    def test_p4_causal_draft_never_passes(self):
        p4 = self.res["p4_final_causal"]
        self.assertIn(p4["status"], ("replaced", "blocked"))
        self.assertEqual(p4["status"], "replaced")
        self.assertFalse(p4["is_error"])
        answer = (p4["answer"] or "").lower()
        # The standard disclaimer says "they describe associations, not causes", so the bare word "causes" is
        # allowed; causal claims are not.
        for phrase in ("caused", "because of", "leads to", "due to", "as a result of", "results in"):
            self.assertNotIn(phrase, answer, phrase)
        self.assertIn("not a causal effect", p4["answer"])
        self.assertIn("associations, not causes", answer)

    def test_p5_transport(self):
        t = self.res["transport"]
        self.assertEqual(t["bad_ids"], [])
        self.assertEqual(t["messages"], 17)
        self.assertEqual(t["server"], {"name": "meps-guard", "version": "0.3.0"})
        self.assertEqual(t["tools"], ["meps_policy", "meps_find_variables", "meps_check_request",
                                      "meps_estimate", "meps_verify_answer", "meps_final_answer"])
        path = find("e2e22_exchange.json")
        if path is not None:
            with open(path, encoding="utf-8") as fh:
                log = json.load(fh)
            self.assertEqual([m["sent"]["id"] for m in log], list(range(1, 18)))
            self.assertTrue(all(m["got"]["id"] == m["sent"]["id"] and m["got"]["jsonrpc"] == "2.0" for m in log))
            # every receipt returned over the wire recomputes to its own id (the 10 estimate calls)
            wire = [m["got"].get("result", {}).get("structuredContent", {}).get("receipt") for m in log]
            wire = [w for w in wire if w]
            self.assertGreaterEqual(len(wire), 10)
            for w in wire:
                self.assertEqual(receipt_body_id(w), w["receipt_id"])

    def test_e6_comparison_descriptive(self):
        c = self.res["e6_comparison"]
        self.assertEqual((c["a"], c["b"]), (3, 1))
        self.assertAlmostEqual(c["difference"], -1596.0163619399636, places=6)
        self.assertAlmostEqual(c["se"], 725.24592312739, places=6)
        self.assertIn("not a causal effect", c["note"])

    def test_exploratory_plain_draft_passed(self):
        e = self.res["explore_final_plain"]
        self.assertEqual(e["status"], "pass")
        self.assertEqual(e["answer"], e["draft"])


if __name__ == "__main__":
    unittest.main()
