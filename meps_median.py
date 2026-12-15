# meps_median.py - AHRQ's median expenditure (medEXP) and its standard error, standard library only.
#
# The rule below is the one the pre-registered test meps-medexp22 (docs/preregistrations/prereg-meps-medexp22.md,
# docs/grades/grade-meps-medexp22.md) found and graded against AHRQ's published hc_use table for 2022:
#   value: the smallest amount whose weighted cumulative share reaches one half (an inverse CDF);
#   SE:    Woodruff (1952), as R's survey::svyquantile(..., ci = TRUE) does it. Take the Taylor-series SE of the
#          weighted share of people at or below the median (indicator x <= median, centred on the observed share),
#          make a t interval with df = PSUs present in the cell minus strata present in the cell, map both ends
#          back to dollars through the same weighted inverse CDF, and SE = (upper - lower) / (2 t).
# It matched AHRQ's value to 1e-8 and SE to 1e-6 on 1,183 + 52 + 5 held-out cells (see the grade).
#
# The design object is meps_est.Design: it needs .rows (tuples of weight, stratum, psu, record), .n_psu, .n_strata
# and ._variance(z) (the linearized variance of a total of per-row values z). Nothing else of meps_est is used.
#
# Made with AI agents working in MV2's name. Copyright 2026 Munim, Inc. Apache-2.0. No person has checked it.
import bisect
import math

__version__ = "0.1.0"
RULE = "le|phat|tgroup"


# ---- Student t quantile without scipy: regularized incomplete beta (continued fraction) + bisection
def _betacf(a, b, x):
    maxit, eps, fpmin = 400, 3e-16, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, maxit + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def betainc(a, b, x):
    """Regularized incomplete beta function I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_cdf(t, df):
    x = df / (df + t * t)
    p = 0.5 * betainc(df / 2.0, 0.5, x)
    return 1.0 - p if t > 0 else p


_QT = {}


def qt975(df):
    """The 0.975 quantile of Student's t with df degrees of freedom (None if df < 1)."""
    if df is None or df < 1:
        return None
    if df not in _QT:
        lo, hi = 0.0, 200.0
        for _ in range(200):
            mid = (lo + hi) / 2.0
            if t_cdf(mid, df) < 0.975:
                lo = mid
            else:
                hi = mid
        _QT[df] = (lo + hi) / 2.0
    return _QT[df]


def inv_cdf(xs, cum, p):
    """Smallest x whose weighted cumulative share reaches p (xs sorted, cum the matching shares)."""
    i = bisect.bisect_left(cum, p)
    if i >= len(xs):
        i = len(xs) - 1
    return xs[i]


class MedianTable:
    """Medians and their SE for any subgroup of one meps_est.Design."""

    def __init__(self, design):
        self.design = design
        self.ws = [row[0] for row in design.rows]
        self.hs = [row[1] for row in design.rows]
        self.ps = [row[2] for row in design.rows]
        self.rs = [row[3] for row in design.rows]

    def cell(self, member, x_all):
        """member: one bool per design row (who is in the cell); x_all: the amount per design row.
        Returns None for an empty cell, else {"value", "se", "n", "df_group", "phat"}; "se" is None when the
        interval for the share leaves (0, 1) or df_group < 1 (AHRQ shows no SE there either)."""
        idx = [j for j, m in enumerate(member) if m]
        pairs = sorted((x_all[j], self.ws[j]) for j in idx)
        if not pairs:
            return None
        xs = [x for x, _ in pairs]
        total = math.fsum(w for _, w in pairs)
        cum, acc = [], 0.0
        for _, w in pairs:
            acc += w
            cum.append(acc / total)
        q = inv_cdf(xs, cum, 0.5)
        psus = set((self.hs[j], self.ps[j]) for j in idx)
        strata = set(self.hs[j] for j in idx)
        df_group = len(psus) - len(strata)
        phat = math.fsum(w for x, w in pairs if x <= q) / total
        z = [0.0] * len(self.ws)
        for j in idx:
            z[j] = self.ws[j] * ((1.0 if x_all[j] <= q else 0.0) - phat) / total
        se_p = math.sqrt(max(0.0, self.design._variance(z)))
        tq = qt975(df_group)
        se = None
        if tq is not None:
            lo, hi = phat - tq * se_p, phat + tq * se_p
            if 0.0 < lo and hi < 1.0:
                se = (inv_cdf(xs, cum, hi) - inv_cdf(xs, cum, lo)) / (2.0 * tq)
        return {"value": q, "se": se, "n": len(idx), "df_group": df_group, "phat": phat}


def median_cell(design, member, x_all):
    """One-off convenience wrapper around MedianTable(design).cell(member, x_all)."""
    return MedianTable(design).cell(member, x_all)
