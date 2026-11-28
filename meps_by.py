#!/usr/bin/env python3
# meps_by.py - many domain estimates from one meps_est.Design in two passes over the records.
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
"""Grouped (svyby-style) estimates for meps_est.

meps_est.Design.estimate(y, domain) makes one pass over every record for each domain. AHRQ's
summary tables have tens of thousands of cells (the 2022 use-and-expenditure table alone is about
19 MB of CSV), so one pass per cell is too slow in plain Python. estimate_by computes the same
numbers for every group at once:

    estimate_by(design, y, keys) -> {group: {"n", "pop", "mean", "se_mean", "total", "se_total"}}

keys(record) returns the groups a record belongs to (an iterable of hashable labels; empty or None
for none). A record may belong to several groups (AHRQ's age variable has three overlapping cuts).

The arithmetic is the same as Design.estimate, step for step: the per-record linearized values
w*d*y and w*d*(y - mean)/W are formed the same way and summed into PSU totals in record order, every
PSU of a stratum counts (a PSU with no member of the group contributes 0, as the whole design is
kept, like SAS's DOMAIN statement and R's svyby on a full design), and strata with one PSU add
nothing. test_meps_by.py checks that each group equals Design.estimate on the same domain.
"""
__version__ = "0.1.0"

import math


def _strata(design):
    """{stratum: [psu, ...]} in first-seen record order, over records with positive weight."""
    out = {}
    for _, h, p, _ in design.rows:
        lst = out.setdefault(h, [])
        if p not in lst:
            lst.append(p)
    return out


def _variance(strata, sums):
    """sums: {(h, p): z_hp} for PSUs with members; absent PSUs of a stratum count as 0."""
    v = 0.0
    for h, psus in strata.items():
        n = len(psus)
        if n < 2:
            continue
        vals = [sums.get((h, p), 0.0) for p in psus]
        m = math.fsum(vals) / n
        v += n / (n - 1.0) * math.fsum((x - m) ** 2 for x in vals)
    return v


def _value(y, r):
    return y(r) if callable(y) else r[y]


def estimate_by(design, y, keys, strata=None):
    """Mean, total and linearized SEs of y for every group that keys() assigns. y is a column name
    or a function of a record; a missing (None) y inside a group raises ValueError, as in
    Design.estimate. Pass strata=_strata(design) to reuse it across calls."""
    if strata is None:
        strata = _strata(design)
    member = []
    acc = {}
    for w, h, p, r in design.rows:
        ks = keys(r)
        if isinstance(ks, (str, bytes)):
            ks = (ks,)
        ks = tuple(dict.fromkeys(ks)) if ks else ()
        if not ks:
            member.append(None)
            continue
        val = _value(y, r)
        if val is None:
            raise ValueError("missing analysis value inside the domain")
        val = float(val)
        member.append((ks, val))
        for g in ks:
            a = acc.get(g)
            if a is None:
                a = acc[g] = {"n": 0, "ws": [], "wys": []}
            a["n"] += 1
            a["ws"].append(w * 1)
            a["wys"].append(w * 1 * val)
    est = {}
    for g, a in acc.items():
        W = math.fsum(a["ws"])
        Y = math.fsum(a["wys"])
        est[g] = {"n": a["n"], "pop": W, "total": Y, "mean": Y / W if W else float("nan")}
    tot_sums = {g: {} for g in est}
    mean_sums = {g: {} for g in est}
    for (w, h, p, _), m in zip(design.rows, member):
        if m is None:
            continue
        ks, val = m
        for g in ks:
            e = est[g]
            ts, ms = tot_sums[g], mean_sums[g]
            k = (h, p)
            ts[k] = ts.get(k, 0.0) + w * 1 * val
            ms[k] = ms.get(k, 0.0) + w * 1 * (val - e["mean"]) / e["pop"]
    for g, e in est.items():
        e["se_total"] = math.sqrt(_variance(strata, tot_sums[g]))
        e["se_mean"] = math.sqrt(_variance(strata, mean_sums[g])) if e["pop"] else float("nan")
    return est
