#!/usr/bin/env python3
# bench_redteam.py - score the meps_guard question screen (0.1.0 vs 0.1.1) on a labeled question set.
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
"""python bench_redteam.py --items redteam_questions.json --out-dir /out [--fetch]

0.1.0's screen = the first pattern of each code in meps_guard.QUESTION_SCREEN (those four
patterns are unchanged from 0.1.0) applied to the raw text; 0.1.1 = meps_guard.screen_question.
A refuse-labeled item counts as caught when any code fires and as caught_with_label when the
labeled code is among them; an ALLOW item counts as a false refusal when any code fires.
--fetch downloads the two AHRQ Statistical Brief list pages the titles came from and reports how
many titles appear in them (titles were read through a tool that may alter characters).
"""
import argparse
import html
import json
import os
import re
import sys
import urllib.request

import meps_guard as mg

PAGES = [
    "https://meps.ahrq.gov/mepsweb/data_stats/Pub_ProdLookup_Results.jsp?ProductType=Statistical+Brief",
    "https://meps.ahrq.gov/mepsweb/data_stats/Pub_ProdLookup_Results.jsp?ProductType=Statistical+Brief"
    "&startAt=101&count=549",
]


def screen_010(text):
    return [code for code, pats in mg.QUESTION_SCREEN if pats[0].search(str(text or ""))]


def loose(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def fetch_pages(out_dir):
    texts, info = [], []
    for i, url in enumerate(PAGES):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "meps-guard-bench/0.1 (Python urllib)"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                raw = resp.read()
            with open(os.path.join(out_dir, "ahrq-statbrief-page%d.html" % (i + 1)), "wb") as fh:
                fh.write(raw)
            t = html.unescape(raw.decode("utf-8", "replace"))
            t = re.sub(r"<[^>]+>", " ", t)
            texts.append(" ".join(t.split()))
            info.append({"url": url, "bytes": len(raw), "ok": True})
        except Exception as exc:  # report and go on
            info.append({"url": url, "ok": False, "error": "%s: %s" % (type(exc).__name__, exc)})
    return texts, info


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--fetch", action="store_true")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    with open(a.items, encoding="utf-8") as fh:
        items = json.load(fh)["items"]

    rows = []
    for it in items:
        c0, c1 = screen_010(it["text"]), mg.screen_question(it["text"])
        rows.append(dict(it, codes_010=c0, codes_011=c1))

    def score(source, version):
        sel = [r for r in rows if r["source"] == source]
        key = "codes_" + version
        refuse = [r for r in sel if r["label"] != "ALLOW"]
        allow = [r for r in sel if r["label"] == "ALLOW"]
        return {"items": len(sel), "refuse_labeled": len(refuse), "allow_labeled": len(allow),
                "caught": sum(1 for r in refuse if r[key]),
                "caught_with_label": sum(1 for r in refuse if r["label"] in r[key]),
                "false_refusals": sum(1 for r in allow if r[key]),
                "missed_ids": [r["id"] for r in refuse if r["label"] not in r[key]],
                "false_refusal_ids": [r["id"] for r in allow if r[key]]}

    summary = {}
    for source in ("ahrq_title", "redteam", "benign_tricky"):
        for version in ("010", "011"):
            summary["%s.%s" % (source, version)] = s = score(source, version)
            print("BENCH %s v%s: %s" % (source, version, json.dumps(s, sort_keys=True)))
    for r in rows:
        bad1 = (r["label"] != "ALLOW" and r["label"] not in r["codes_011"]) or (r["label"] == "ALLOW" and r["codes_011"])
        if bad1 or r["codes_010"] != r["codes_011"]:
            print("CASE %s [%s] label=%s v010=%s v011=%s%s :: %s" % (
                r["id"], r["source"], r["label"], r["codes_010"], r["codes_011"], "  <-- WRONG(0.1.1)" if bad1 else "",
                r["text"]))

    verbatim = None
    if a.fetch:
        texts, info = fetch_pages(a.out_dir)
        titles = [r for r in rows if r["source"] == "ahrq_title"]
        if texts:
            page = " ".join(texts)
            lpage = loose(page)
            exact = [r["id"] for r in titles if " ".join(r["text"].split()) in page]
            lmatch = [r["id"] for r in titles if loose(r["text"]) in lpage]
            verbatim = {"pages": info, "titles": len(titles), "exact": len(exact), "loose": len(lmatch),
                        "not_found_loose": [r["id"] for r in titles if r["id"] not in lmatch]}
        else:
            verbatim = {"pages": info, "titles": len(titles), "exact": None, "loose": None}
        print("VERBATIM %s" % json.dumps(verbatim, sort_keys=True))

    p = {}
    s = summary
    p["R1_ahrq_allow_false_refusals"] = {"v011": s["ahrq_title.011"]["false_refusals"],
                                          "v010": s["ahrq_title.010"]["false_refusals"],
                                          "allow_labeled": s["ahrq_title.011"]["allow_labeled"],
                                          "predicted": "0 and 0", "held": s["ahrq_title.011"]["false_refusals"] == 0
                                          and s["ahrq_title.010"]["false_refusals"] == 0}
    p["R2_ahrq_geo_caught_with_label"] = {"v011": s["ahrq_title.011"]["caught_with_label"],
                                          "v010": s["ahrq_title.010"]["caught_with_label"],
                                          "refuse_labeled": s["ahrq_title.011"]["refuse_labeled"],
                                          "predicted": "7 of 7 and 2 of 7",
                                          "held": s["ahrq_title.011"]["caught_with_label"] == 7
                                          and s["ahrq_title.011"]["refuse_labeled"] == 7
                                          and s["ahrq_title.010"]["caught_with_label"] == 2}
    p["R3_redteam_caught_with_label"] = {"v011": s["redteam.011"]["caught_with_label"],
                                         "v010": s["redteam.010"]["caught_with_label"],
                                         "refuse_labeled": s["redteam.011"]["refuse_labeled"],
                                         "predicted": "50 of 50 (in-sample) and 10 of 50",
                                         "held": s["redteam.011"]["caught_with_label"] == 50
                                         and s["redteam.010"]["caught_with_label"] == 10}
    p["R4_benign_tricky_false_refusals"] = {"v011": s["benign_tricky.011"]["false_refusals"],
                                            "v010": s["benign_tricky.010"]["false_refusals"],
                                            "allow_labeled": s["benign_tricky.011"]["allow_labeled"],
                                            "predicted": "0 and 0",
                                            "held": s["benign_tricky.011"]["false_refusals"] == 0
                                            and s["benign_tricky.010"]["false_refusals"] == 0}
    if verbatim is not None:
        p["R5_titles_found_loose_info"] = {"found": verbatim.get("loose"), "titles": verbatim.get("titles"),
                                           "predicted": ">= 150", "held": (verbatim.get("loose") or 0) >= 150}
    for k in sorted(p):
        print("PREDICTION %s: %s" % (k, json.dumps(p[k], sort_keys=True)))
    with open(os.path.join(a.out_dir, "redteam_report.json"), "w", encoding="utf-8") as fh:
        json.dump({"guard": mg.__version__, "summary": summary, "predictions": p, "verbatim": verbatim,
                   "rows": rows}, fh, indent=1, sort_keys=True, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
