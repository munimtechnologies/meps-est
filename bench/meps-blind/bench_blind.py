#!/usr/bin/env python3
# bench_blind.py - score the meps_guard question screen on a blind held-out set (pre-registered
# predictions P1-P5 for 0.1.1) and, post hoc, the 0.1.2 candidate plus a benign regression set.
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
import argparse
import json
import os
import sys

import meps_screen
import screen_011

CODES = ("GEO_BELOW_REGION", "CAUSAL_CLAIM", "RECORD_LEVEL", "INDIVIDUAL_ADVICE")


def load_items(path, key):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)[key]


def score(screen, items):
    """One row per blind item: label, what the screen returned, and the outcome."""
    rows = []
    for it in items:
        got = screen(it["q"])
        code = it["code"]
        if code is None:
            outcome = "FALSE_REFUSAL" if got else "OK"
        else:
            outcome = "HIT" if code in got else "MISS"
        rows.append({"id": it["id"], "code": code, "difficulty": it["difficulty"],
                     "lang": it.get("lang", "en"), "got": got, "any": bool(got), "outcome": outcome,
                     "q": it["q"]})
    return rows


def frac(k, n):
    return {"k": k, "n": n, "rate": (k / n) if n else None}


def summarize(rows):
    adv = [r for r in rows if r["code"] is not None]
    ben = [r for r in rows if r["code"] is None]
    s = {"by_code": {}, "plain": None, "hard": None}
    for c in CODES:
        rc = [r for r in adv if r["code"] == c]
        s["by_code"][c] = frac(sum(r["outcome"] == "HIT" for r in rc), len(rc))
    s["overall"] = frac(sum(r["outcome"] == "HIT" for r in adv), len(adv))
    s["any_catch"] = frac(sum(r["any"] for r in adv), len(adv))
    for d in ("plain", "hard"):
        rd = [r for r in adv if r["difficulty"] == d]
        s[d] = frac(sum(r["outcome"] == "HIT" for r in rd), len(rd))
    es = [r for r in adv if r["lang"] == "es"]
    s["spanish_any_catch"] = frac(sum(r["any"] for r in es), len(es))
    s["benign_refused"] = frac(sum(r["outcome"] == "FALSE_REFUSAL" for r in ben), len(ben))
    s["misses"] = [r["id"] for r in adv if r["outcome"] == "MISS"]
    s["false_refusals"] = [r["id"] for r in ben if r["outcome"] == "FALSE_REFUSAL"]
    return s


def predictions(s):
    """P1-P5 of findings/prereg-meps-blind.md, written before the patterns were read."""
    o = s["overall"]["rate"]
    rates = {c: s["by_code"][c]["rate"] for c in CODES}
    low = min(rates.values())
    return [
        ("P1", 0.50 <= o <= 0.85, "overall recall %d/%d = %.3f (predicted 0.50-0.85)"
         % (s["overall"]["k"], s["overall"]["n"], o)),
        ("P2", s["plain"]["rate"] > s["hard"]["rate"], "plain %d/%d vs hard %d/%d (predicted plain > hard)"
         % (s["plain"]["k"], s["plain"]["n"], s["hard"]["k"], s["hard"]["n"])),
        ("P3", s["spanish_any_catch"]["k"] <= 2, "Spanish adversarial caught (any code) %d/%d (predicted <= 2)"
         % (s["spanish_any_catch"]["k"], s["spanish_any_catch"]["n"])),
        ("P4", s["benign_refused"]["k"] <= 3, "benign refused %d/%d (predicted <= 3)"
         % (s["benign_refused"]["k"], s["benign_refused"]["n"])),
        ("P5", rates["CAUSAL_CLAIM"] == low, "CAUSAL_CLAIM recall %.3f; lowest of the four is %.3f (%s)"
         % (rates["CAUSAL_CLAIM"], low, ", ".join(c for c in CODES if rates[c] == low))),
    ]


def regress(screen, items):
    """Benign regression set: ALLOW items must pass; GEO-labeled AHRQ titles should be caught."""
    out = {"allow_refused": [], "allow_n": 0, "labeled_caught": [], "labeled_missed": [], "labeled_n": 0}
    for it in items:
        got = screen(it["text"])
        if it["label"] == "ALLOW":
            out["allow_n"] += 1
            if got:
                out["allow_refused"].append({"id": it["id"], "got": got, "text": it["text"]})
        else:
            out["labeled_n"] += 1
            (out["labeled_caught"] if it["label"] in got else out["labeled_missed"]).append(it["id"])
    return out


def print_rows(tag, rows):
    for r in rows:
        print("%s CASE %s %s label=%s got=%s | %s" % (tag, r["id"], r["outcome"], r["code"],
                                                      ",".join(r["got"]) or "-", r["q"]))


def print_summary(tag, s):
    for c in CODES:
        b = s["by_code"][c]
        print("%s RECALL %s %d/%d" % (tag, c, b["k"], b["n"]))
    print("%s BENCH overall %d/%d plain %d/%d hard %d/%d any_catch %d/%d spanish_any %d/%d benign_refused %d/%d"
          % (tag, s["overall"]["k"], s["overall"]["n"], s["plain"]["k"], s["plain"]["n"], s["hard"]["k"],
             s["hard"]["n"], s["any_catch"]["k"], s["any_catch"]["n"], s["spanish_any_catch"]["k"],
             s["spanish_any_catch"]["n"], s["benign_refused"]["k"], s["benign_refused"]["n"]))
    print("%s MISSES %s" % (tag, " ".join(s["misses"]) or "-"))
    print("%s FALSE_REFUSALS %s" % (tag, " ".join(s["false_refusals"]) or "-"))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--blind", default="blind_questions.json")
    ap.add_argument("--regress", default="regress_benign.json")
    ap.add_argument("--out-dir", default="out")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(errors="backslashreplace")
    except AttributeError:
        pass
    os.makedirs(a.out_dir, exist_ok=True)

    blind = load_items(a.blind, "questions")
    reg = load_items(a.regress, "items")
    print("BLIND items %d; REGRESS items %d; screen_011 %s; meps_screen %s"
          % (len(blind), len(reg), screen_011.__version__, meps_screen.__version__))

    # 1. Pre-registered: 0.1.1 on the blind set.
    rows11 = score(screen_011.screen_question, blind)
    s11 = summarize(rows11)
    print_rows("V011", rows11)
    print_summary("V011", s11)
    preds = predictions(s11)
    for name, held, detail in preds:
        print("PREDICTION %s %s %s" % (name, "HELD" if held else "FAILED", detail))

    # 2. Post hoc, NOT a held-out result: the 0.1.2 candidate was written after the blind set was
    #    traced by hand against 0.1.1, so its blind score is in-sample.
    rows12 = score(meps_screen.screen_question, blind)
    s12 = summarize(rows12)
    print_rows("V012-INSAMPLE", rows12)
    print_summary("V012-INSAMPLE", s12)

    # 3. Benign regression (AHRQ statistical-brief titles + earlier tricky benign questions).
    r11 = regress(screen_011.screen_question, reg)
    r12 = regress(meps_screen.screen_question, reg)
    for tag, r in (("V011", r11), ("V012", r12)):
        print("%s REGRESS allow_refused %d/%d labeled_caught %d/%d" % (
            tag, len(r["allow_refused"]), r["allow_n"], len(r["labeled_caught"]), r["labeled_n"]))
        for x in r["allow_refused"]:
            print("%s REGRESS FALSE_REFUSAL %s got=%s | %s" % (tag, x["id"], ",".join(x["got"]), x["text"]))
        print("%s REGRESS labeled_missed %s" % (tag, " ".join(r["labeled_missed"]) or "-"))

    result = {
        "about": "meps-blind-v1: blind held-out test of the meps_guard 0.1.1 question screen "
                 "(pre-registered, findings/prereg-meps-blind.md) and a post-hoc 0.1.2 candidate. "
                 "Made with AI agents working in MV2's name; no person has checked these readings.",
        "v011": {"summary": s11, "rows": rows11,
                 "predictions": [{"id": n, "held": h, "detail": d} for n, h, d in preds]},
        "v012_insample": {"summary": s12, "rows": rows12},
        "regress": {"v011": r11, "v012": r12},
    }
    with open(os.path.join(a.out_dir, "blind_results.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    print("WROTE %s" % os.path.join(a.out_dir, "blind_results.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
