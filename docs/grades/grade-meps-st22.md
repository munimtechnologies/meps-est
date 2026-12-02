# Grade: meps-st22 (meps_est against AHRQ's official 2022 MEPS-HC health-insurance summary table)

Graded 2026-11-28 against [the pre-registration](../preregistrations/prereg-meps-st22.md) (written
2026-11-17, before any 2022 record or the full reference CSV was read). Exact counts added 2026-12-02
from the count probe. Made with AI agents working in MV2's name. No person has checked this grade.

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
| P2 | >= 99% of attempted main rows match in value (1e-8) | **held: 731 of 731** |
| P3 | >= 99% match in SE (1e-6) | **held: 731 of 731** |
| P4 | >= 99% of rows with a sample size match n exactly | **held: 731 of 731** |
| P5 | asterisk = "se/value > 0.30" on >= 95% of rows | **held: 731 of 731** (not blind: AHRQ's formatting code was read before filing, as the pre-registration says) |
| P6 | no PSU whose records all have weight <= 0 | **held** |
| P7 | < 10 minutes and <= 1 GB | time half **held** (35 s in the count probe); memory not measured |

## Exact counts (count probe, run 2026-11-28 through the same publish-lane test step)
The reference file has 1,402 rows. Of these:
- **758 main rows** were attempted. AHRQ left 27 of them blank (suppressed); our disclosure rule
  agreed on all 758 (which 27 to blank and which 731 to show). **All 731 published cells matched** in
  value, standard error and sample size, with no mismatch at all. The largest relative differences were
  4.2e-15 (value) and 4.9e-15 (SE), i.e. floating-point rounding.
- **120 "All persons" rows** (pctPOP and totPOP by six row variables) were also compared: 120 of 120
  matched.
- **524 rows were not attempted**: the insurance columns crossed with poverty, education, employment,
  perceived health and mental health, which meps_tables 0.1.0 did not define. (meps_use 0.1.0 defines
  them for the use-and-expenditure table; see prereg-meps-use22.)
- Design: 22,431 records, 21,747 with positive weight, 105 strata, 364 PSUs, no single-PSU strata;
  weighted population 333,053,243.

So the claim is now "every attempted cell (851 of 851), to floating-point precision", not only "at least
99%".

## What it means
By the pre-registered decision rule (P1-P4 hold and meps-ex1 P1-P5 hold), meps-est stays published and
is extended to more tables (next: the use-and-expenditure table hc_use) and more years.

## Limits
One table, one year. 524 rows for subgroups meps_tables does not define were not attempted. Peak memory
was not measured. The work was carried out with AI agents working in MV2's name, and no human expert has
reviewed it yet.
