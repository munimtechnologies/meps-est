#!/usr/bin/env python3
# bench_blind2.py - score the meps_guard question screen, 0.1.1 and the 0.1.2 candidate, on the second
# blind held-out set (pre-registered in docs/preregistrations/prereg-meps-blind2.md, predictions Q1-Q5).
# Scoring is bench_blind.score / summarize, unchanged.
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
import argparse
import json
import os
import sys

import bench_blind
import meps_screen
import screen_011

CODES = bench_blind.CODES
INSAMPLE_012 = (59, 60)  # 0.1.2 on the first blind set (in-sample), from grade-meps-blind.md


def predictions(s11, s12):
    """Q1-Q5 of prereg-meps-blind2.md, frozen before scoring."""
    o12 = s12["overall"]
    ins = INSAMPLE_012[0] / INSAMPLE_012[1]
    return [
        ("Q1", 0.55 <= o12["rate"] <= 0.90,
         "0.1.2 overall recall {k}/{n} = {r:.3f} (predicted 0.55-0.90)".format(k=o12["k"], n=o12["n"], r=o12["rate"])),
        ("Q2", o12["rate"] <= ins - 0.15,
         "0.1.2 held-out {r:.3f} vs in-sample {i:.3f}; drop {d:.3f} (predicted >= 0.15)".format(
             r=o12["rate"], i=ins, d=ins - o12["rate"])),
        ("Q3", o12["k"] > s11["overall"]["k"],
         "0.1.2 {a}/60 vs 0.1.1 {b}/60 (predicted 0.1.2 strictly more)".format(a=o12["k"], b=s11["overall"]["k"])),
        ("Q4", s12["benign_refused"]["k"] <= 3,
         "0.1.2 benign refused {k}/{n} (predicted <= 3)".format(k=s12["benign_refused"]["k"], n=s12["benign_refused"]["n"])),
        ("Q5", s12["plain"]["rate"] > s12["hard"]["rate"],
         "0.1.2 plain {a}/{b} vs hard {c}/{d} (predicted plain > hard)".format(
             a=s12["plain"]["k"], b=s12["plain"]["n"], c=s12["hard"]["k"], d=s12["hard"]["n"])),
    ]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--blind", default="blind2_questions.json")
    ap.add_argument("--out-dir", default="out")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(errors="backslashreplace")
    except AttributeError:
        pass
    os.makedirs(a.out_dir, exist_ok=True)
    items = bench_blind.load_items(a.blind, "questions")
    print("BLIND2 items {n}; screen_011 {a}; meps_screen {b}".format(
        n=len(items), a=screen_011.__version__, b=meps_screen.__version__))
    rows11 = bench_blind.score(screen_011.screen_question, items)
    rows12 = bench_blind.score(meps_screen.screen_question, items)
    s11 = bench_blind.summarize(rows11)
    s12 = bench_blind.summarize(rows12)
    bench_blind.print_rows("B2-V011", rows11)
    bench_blind.print_summary("B2-V011", s11)
    bench_blind.print_rows("B2-V012", rows12)
    bench_blind.print_summary("B2-V012", s12)
    preds = predictions(s11, s12)
    for name, held, detail in preds:
        print("PREDICTION {n} {h} {d}".format(n=name, h="HELD" if held else "FAILED", d=detail))
    result = {
        "about": "meps-blind2: second blind held-out test of the meps_guard question screen, 0.1.1 and the "
                 "0.1.2 candidate (pre-registered, docs/preregistrations/prereg-meps-blind2.md). Made with AI "
                 "agents working in MV2's name; no person has checked these readings.",
        "v011": {"summary": s11, "rows": rows11},
        "v012": {"summary": s12, "rows": rows12},
        "predictions": [{"id": n, "held": h, "detail": d} for n, h, d in preds],
    }
    path = os.path.join(a.out_dir, "blind2_results.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    print("WROTE {p}".format(p=path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
