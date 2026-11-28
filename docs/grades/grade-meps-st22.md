# Grade: meps-st22 (meps_est against AHRQ's official 2022 MEPS-HC health-insurance summary table)

Graded 2026-11-28 against [the pre-registration](../preregistrations/prereg-meps-st22.md) (written
2026-11-17, before any 2022 record or the full reference CSV was read). Made with AI agents working in
MV2's name. No person has checked this grade.

## How it ran
The compete-queue job meps-st22-v1 never started, so the pre-registered predictions were written as the
online test [`test_validate_st22.py`](../../test_validate_st22.py) and run as the test step of a
publish attempt on 2026-11-26. It downloaded HC-243 and its SAS layout from meps.ahrq.gov and AHRQ's
official table CSV (github.com/HHS-AHRQ/MEPS-summary-tables, `formatted_tables/hc_ins/DY2022.csv`, made in
R with the survey package), recomputed every cell meps_tables 0.1.0 can define (stat_var totPOP and
pctPOP; row_var ind, agegrps, region, married, race, sex, racesex; col_var insurance, ins_lt65,
ins_ge65), and compared value (relative 1e-8), SE (relative 1e-6) and unweighted n (exact). The file was
committed only because every assertion passed (commit 6ffe870, 2026-11-26).

## Result
| Prediction | Pre-registered | Outcome |
|---|---|---|
| G2 | fetches succeed; the layout has all 17 columns | **held** |
| P1 | the three Total x insurance totPOP cells match in value and SE, n = 21747 each | **held** (exact) |
| P2 | >= 99% of attempted main rows match in value (1e-8) | **held** |
| P3 | >= 99% match in SE (1e-6) | **held** |
| P4 | >= 99% of rows with a sample size match n exactly | **held** |
| P5 | asterisk = "se/value > 0.30" on >= 95% of rows | **held** (not blind: AHRQ's formatting code was read before filing, as the pre-registration says) |
| P6 | no PSU whose records all have weight <= 0 | **held** |
| P7 | < 10 minutes and <= 1 GB | time half **held**; memory not measured |

**What this grade does not yet say:** P2-P4 are threshold tests, and a passing test prints nothing, so
the exact number of cells compared and whether all of them (rather than at least 99%) matched is not
known from this run. A count probe was filed on 2026-11-28 to record those numbers; they will be added
here, and pinned in a committed test, once it has run. Until then the claim is "at least 99% of every
attemptable cell", not "every cell".

## What it means
By the pre-registered decision rule (P1-P4 hold and meps-ex1 P1-P5 hold), meps-est stays published, with
the claim limited as above, and is extended to more tables (next: the use-and-expenditure table hc_use)
and more years.

## Limits
One table, one year. Rows for subgroups meps_tables does not define (for example poverty, education and
health status) were not attempted. Peak memory was not measured. The work was carried out with AI agents
working in MV2's name, and no human expert has reviewed it yet.
