#!/usr/bin/env python3
# meps_use.py - reproduce AHRQ's official MEPS-HC use-and-expenditure summary table (hc_use).
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
"""Check meps_est against AHRQ's official MEPS-HC use-and-expenditure table, cell by cell.

AHRQ publishes the numbers behind its interactive MEPS-HC summary tables as CSV files in
github.com/HHS-AHRQ/MEPS-summary-tables (formatted_tables/hc_use/DY<year>.csv). The 2022 file has
58,771 rows: nine statistics, each by a row variable and a column variable. This module rebuilds
the person-level (full-year consolidated file) statistics:

    totPOP    number of people (thousands)
    pctEXP    percent of people with an expense
    totEXP    total expenditures (millions of dollars)
    meanEXP0  mean expenditure per person (dollars)
    meanEXP   mean expenditure per person with an expense (dollars)

by every pair of the twelve demographic variables (ind, agegrps, region, married, race, sex,
poverty, health, mnhlth, education, employed, insurance; "All persons" is the margin), and by source
of payment (sop) against each of them. Statistics that need the event files (totEVT, meanEVT,
avgEVT), the median (medEXP) and every row or column of event type are counted and reported as
not attempted.

Definitions (from AHRQ's code/add_subgrps.R, code/use1_POP_EXP0.R and use2_EXP.R, and checked
against the national cells of the 2022 table on 2026-11-28):
- sop "Any source" = TOTEXP, "Out of pocket" = TOTSLF, "Private" = TOTPRV + TOTTRI, "Medicare" =
  TOTMCR, "Medicaid" = TOTMCD, "Other" = TOTOFD + TOTSTL + TOTOSR + TOTVA + TOTWCP.
- In a sop cell, totPOP and pctEXP count people with a positive amount from that source, totEXP and
  meanEXP0 use that source's amount for everyone in the group, meanEXP is over people with a positive
  amount, and the published sample size is the number of people with a positive amount.
- In a demographic cell, the published sample size is the number of people in the cell for every
  statistic (meanEXP included), and meanEXP is the mean over people in the cell with TOTEXP > 0
  (a domain of the full design, as R's subset() keeps it).

    estimates = compute(recs)            # {(stat, row_var, row_level, col_var, col_level): (value, se, n)}
    report = reproduce(recs, ref_rows)   # compares with AHRQ's CSV rows
"""
__version__ = "0.1.0"

import math

import meps_by as mb
import meps_est as me
import meps_tables as mt

ALL = "All persons"
POVCAT = {1: "Negative or poor", 2: "Near-poor", 3: "Low income", 4: "Middle income", 5: "High income"}
HEALTH = {1: "Excellent", 2: "Very good", 3: "Good", 4: "Fair", 5: "Poor"}
EDUCATION = {1: "Less than high school", 2: "High school", 3: "Some college", 9: "Inapplicable (age < 18)"}
EMPLOYED = {1: "Employed", 2: "Not employed", 9: "Inapplicable (age < 16)"}
# hc_use uses the first two age cuts of add_subgrps.R (agegrps and agegrps_v2X), not the 12-group cut.
AGE_LABELS = frozenset(mt.AGE_CUTS[0][1]) | frozenset(mt.AGE_CUTS[1][1])
DEMO_VARS = ("ind", "agegrps", "region", "married", "race", "sex", "poverty", "health", "mnhlth",
             "education", "employed", "insurance")
SOP = (("Any source", ("TOTEXP",)), ("Out of pocket", ("TOTSLF",)), ("Private", ("TOTPRV", "TOTTRI")),
       ("Medicare", ("TOTMCR",)), ("Medicaid", ("TOTMCD",)),
       ("Other", ("TOTOFD", "TOTSTL", "TOTOSR", "TOTVA", "TOTWCP")))
SOP_LABELS = tuple(label for label, _ in SOP)
EXP_VARS = tuple(sorted(set(v for _, vs in SOP for v in vs)))
STATS = ("totPOP", "pctEXP", "totEXP", "meanEXP0", "meanEXP")


def columns(year):
    """Every public-use column this module reads for one year."""
    yy = "%02d" % (year % 100)
    extra = ["POVCAT%s" % yy, "RTHLTH53", "RTHLTH42", "RTHLTH31", "MNHLTH53", "MNHLTH42", "MNHLTH31",
             "EDUCYR", "EMPST53", "EMPST42", "EMPST31"] + [v + yy for v in EXP_VARS]
    out = []
    for c in mt.columns(year) + extra:
        if c not in out:
            out.append(c)
    return out


def education_code(educyr, agelast):
    """add_subgrps.R (years outside 2012-2015): 1*less_than_hs + 2*high_school + 3*some_college from
    EDUCYR (a negative code gives 0, i.e. Missing; NA stays NA), then 9 when AGELAST < 18."""
    if educyr is None:
        code = None
    else:
        code = 1 * (0 <= educyr < 12) + 2 * (educyr == 12) + 3 * (educyr > 12)
    if agelast is not None and agelast < 18:
        code = 9
    return code


def employed_code(empst53, empst42, empst31, agelast):
    """add_subgrps.R: last non-negative EMPST round; 1 = employed, > 1 = not employed; 9 when that is
    NA and AGELAST < 16."""
    emp = mt._coalesce_nonneg(empst53, empst42, empst31)
    if emp is None:
        return 9 if agelast is not None and agelast < 16 else None
    return 1 if emp == 1 else 2


def derive(rec, year):
    """Subgroup labels and source-of-payment amounts for one person record."""
    yy = "%02d" % (year % 100)
    base = mt.derive(rec, year)
    agelast = base["agelast"]
    rows = base["rows"]
    groups = {
        "ind": {"Total"},
        "agegrps": set(l for l in rows["agegrps"] if l in AGE_LABELS),
        "region": set(rows["region"]),
        "married": set(rows["married"]),
        "race": set(rows["race"]),
        "sex": set(rows["sex"]),
        "poverty": {POVCAT.get(rec.get("POVCAT%s" % yy))},
        "health": {HEALTH.get(mt._coalesce_nonneg(rec.get("RTHLTH53"), rec.get("RTHLTH42"), rec.get("RTHLTH31")))},
        "mnhlth": {HEALTH.get(mt._coalesce_nonneg(rec.get("MNHLTH53"), rec.get("MNHLTH42"), rec.get("MNHLTH31")))},
        "education": {EDUCATION.get(education_code(rec.get("EDUCYR"), agelast))},
        "employed": {EMPLOYED.get(employed_code(rec.get("EMPST53"), rec.get("EMPST42"), rec.get("EMPST31"), agelast))},
        "insurance": {mt.INSCOV.get(rec.get("INSCOV%s" % yy)), mt.INSURC.get(rec.get("INSURC%s" % yy))},
    }
    for v in groups:
        groups[v] = set(l for l in groups[v] if l is not None and l != "Missing")
    sop = {}
    for label, parts in SOP:
        sop[label] = float(sum((rec.get(p + yy) or 0) for p in parts))
    return {"PERWT": base["PERWT"], "VARSTR": base["VARSTR"], "VARPSU": base["VARPSU"],
            "agelast": agelast, "groups": groups, "sop": sop}


def compute(recs, pairs=None):
    """All attemptable cells on AHRQ's scale: {(stat, row_var, row_level, col_var, col_level):
    (value, se, n)}, both orientations. pairs (optional) limits the demographic pairs computed."""
    design = me.Design(recs)
    strata = mb._strata(design)
    for _, _, _, r in design.rows:
        r["_ks"] = {v: tuple(sorted(r["groups"].get(v, ()))) + (ALL,) for v in DEMO_VARS}
        r["_pos"] = r["sop"]["Any source"] > 0
    cells = {}

    def k_all(r):
        return r["_k"]

    def k_pos(r):
        return r["_k"] if r["_pos"] else None

    for i, a in enumerate(DEMO_VARS):
        for b in DEMO_VARS[i:]:
            if pairs is not None and (a, b) not in pairs and (b, a) not in pairs:
                continue
            for _, _, _, r in design.rows:
                kb = r["_ks"][b]
                r["_k"] = tuple((x, y) for x in r["_ks"][a] for y in kb)
            pop = mb.estimate_by(design, lambda r: 1.0, k_all, strata)
            pct = mb.estimate_by(design, lambda r: 1.0 if r["_pos"] else 0.0, k_all, strata)
            exp = mb.estimate_by(design, lambda r: r["sop"]["Any source"], k_all, strata)
            pos = mb.estimate_by(design, lambda r: r["sop"]["Any source"], k_pos, strata)
            for g, e in pop.items():
                n = e["n"]
                vals = {"totPOP": (e["total"] / 1e3, e["se_total"] / 1e3),
                        "pctEXP": (pct[g]["mean"] * 100.0, pct[g]["se_mean"] * 100.0),
                        "totEXP": (exp[g]["total"] / 1e6, exp[g]["se_total"] / 1e6),
                        "meanEXP0": (exp[g]["mean"], exp[g]["se_mean"])}
                if g in pos:
                    vals["meanEXP"] = (pos[g]["mean"], pos[g]["se_mean"])
                for stat, (v, s) in vals.items():
                    cells[(stat, a, g[0], b, g[1])] = (v, s, n)
                    cells[(stat, b, g[1], a, g[0])] = (v, s, n)
    for a in DEMO_VARS:
        for _, _, _, r in design.rows:
            r["_k"] = r["_ks"][a]
        for label in SOP_LABELS:
            ind = mb.estimate_by(design, lambda r: 1.0 if r["sop"][label] > 0 else 0.0, k_all, strata)
            tot = mb.estimate_by(design, lambda r: r["sop"][label], k_all, strata)
            pos = mb.estimate_by(design, lambda r: r["sop"][label],
                                 lambda r: r["_k"] if r["sop"][label] > 0 else None, strata)
            for g, e in ind.items():
                n = pos[g]["n"] if g in pos else 0
                vals = {"totPOP": (e["total"] / 1e3, e["se_total"] / 1e3),
                        "pctEXP": (e["mean"] * 100.0, e["se_mean"] * 100.0),
                        "totEXP": (tot[g]["total"] / 1e6, tot[g]["se_total"] / 1e6),
                        "meanEXP0": (tot[g]["mean"], tot[g]["se_mean"])}
                if g in pos:
                    vals["meanEXP"] = (pos[g]["mean"], pos[g]["se_mean"])
                for stat, (v, s) in vals.items():
                    cells[(stat, a, g, "sop", label)] = (v, s, n)
                    cells[(stat, "sop", label, a, g)] = (v, s, n)
    info = {"records_used": len(design.rows), "nonpositive": design.n_nonpositive,
            "strata": design.n_strata, "psus": design.n_psu,
            "singleton_strata": len(design.singleton_strata), "pop": design.population}
    return cells, info


def attemptable(stat, row_var, col_var):
    if stat not in STATS:
        return False
    if row_var in DEMO_VARS and col_var in DEMO_VARS:
        return True
    return (row_var == "sop" and col_var in DEMO_VARS) or (col_var == "sop" and row_var in DEMO_VARS)


def suppressed(stat, value, se, n):
    """AHRQ's disclosure rule (functions_format.R) on the published scale: suppress when RSE > 0.5,
    except a percentage under 10% with RSE < (0.1/p - 1)/1.96 (p as a proportion); always when the
    sample size is under 60 or the SE is 0."""
    rse = se / value if value else math.inf
    sup = rse > 0.5
    if stat.startswith("pct"):
        p = value / 100.0
        if 0 < p < 0.1 and rse < (0.1 / p - 1) / 1.96:
            sup = False
    if n < 60 or se == 0:
        sup = True
    return sup


def _new_group():
    return {"rows": 0, "suppressed": 0, "missing": 0, "value_ok": 0, "se_ok": 0, "n_ok": 0,
            "n_checked": 0, "max_rel_value": 0.0, "max_rel_se": 0.0}


def reproduce(recs, ref_rows, value_tol=1e-8, se_tol=1e-6, pairs=None):
    """Compare every attemptable reference row with compute(recs). Returns a report dict."""
    cells, info = compute(recs, pairs)
    groups = {}
    not_attempted = {}
    mismatches = []
    sup_check = {"rows": 0, "agree": 0, "disagree_first50": []}
    star = {"rows": 0, "agree": 0, "disagree_first50": []}
    for i, row in enumerate(ref_rows):
        stat, rv, rl = row.get("stat_var"), row.get("row_var"), row.get("rowLevels")
        cv, cl = row.get("col_var"), row.get("colLevels")
        if not attemptable(stat, rv, cv) or (pairs is not None and rv in DEMO_VARS and cv in DEMO_VARS
                                             and (rv, cv) not in pairs and (cv, rv) not in pairs):
            k = "%s|%s|%s" % (stat, rv, cv)
            not_attempted[k] = not_attempted.get(k, 0) + 1
            continue
        part = "sop" if "sop" in (rv, cv) else "demo"
        g = groups.setdefault("%s|%s" % (part, stat), _new_group())
        g["rows"] += 1
        value, se, n_ref = mt._num(row.get("value")), mt._num(row.get("se")), mt._num(row.get("sample_size"))
        ours = cells.get((stat, rv, rl, cv, cl))
        ahrq_sup = value is None or se is None
        if ours is not None:
            ours_sup = suppressed(stat, ours[0], ours[1], ours[2])
            sup_check["rows"] += 1
            if ours_sup == ahrq_sup:
                sup_check["agree"] += 1
            elif len(sup_check["disagree_first50"]) < 50:
                sup_check["disagree_first50"].append({"line": i + 2, "stat": stat, "row_var": rv, "row": rl,
                                                      "col_var": cv, "col": cl, "ahrq_suppressed": ahrq_sup,
                                                      "ours": list(ours)})
        if ahrq_sup:
            g["suppressed"] += 1
            continue
        if ours is None:
            g["missing"] += 1
            mismatches.append({"line": i + 2, "part": part, "stat": stat, "row_var": rv, "row": rl,
                               "col_var": cv, "col": cl, "ref_value": value, "ours_value": None,
                               "ref_se": se, "ours_se": None, "ref_n": n_ref, "ours_n": None})
            continue
        ov, os_, on = ours
        rv_ = mt.rel_diff(ov, value)
        rs_ = mt.rel_diff(os_, se)
        v_ok = rv_ <= value_tol
        s_ok = rs_ <= se_tol
        n_ok = None
        if n_ref is not None:
            g["n_checked"] += 1
            n_ok = int(n_ref) == on
            g["n_ok"] += n_ok
        g["value_ok"] += v_ok
        g["se_ok"] += s_ok
        g["max_rel_value"] = max(g["max_rel_value"], rv_)
        g["max_rel_se"] = max(g["max_rel_se"], rs_)
        if not (v_ok and s_ok and n_ok is not False):
            mismatches.append({"line": i + 2, "part": part, "stat": stat, "row_var": rv, "row": rl,
                               "col_var": cv, "col": cl, "ref_value": value, "ours_value": ov,
                               "ref_se": se, "ours_se": os_, "ref_n": n_ref, "ours_n": on})
        if value > 0:
            star["rows"] += 1
            pred = se / value > 0.30
            got = (row.get("asterisk") or "").strip() == "*"
            if pred == got:
                star["agree"] += 1
            elif len(star["disagree_first50"]) < 50:
                star["disagree_first50"].append({"line": i + 2, "stat": stat, "row_var": rv, "row": rl,
                                                 "col_var": cv, "col": cl, "value": value, "se": se,
                                                 "asterisk": row.get("asterisk"), "n": n_ref})
    keys = ("rows", "suppressed", "missing", "value_ok", "se_ok", "n_ok", "n_checked")
    totals = {}
    for part in ("demo", "sop", "all"):
        sel = [gr for k, gr in groups.items() if part == "all" or k.startswith(part + "|")]
        t = {k: sum(gr[k] for gr in sel) for k in keys}
        t["compared"] = t["rows"] - t["suppressed"]
        totals[part] = t
    return {
        "design": info,
        "tolerances": {"value_rel": value_tol, "se_rel": se_tol},
        "totals": totals,
        "groups": groups,
        "not_attempted": not_attempted,
        "reference_rows": len(ref_rows),
        "asterisk_rule_rse_gt_0.30": star,
        "suppression_rule": sup_check,
        "mismatches_first200": mismatches[:200],
        "mismatch_count": len(mismatches),
        "cells_computed": len(cells),
    }
