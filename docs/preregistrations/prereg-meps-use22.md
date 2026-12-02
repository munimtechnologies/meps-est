# Pre-registration: meps-use22 (meps_est against AHRQ's official 2022 MEPS-HC use-and-expenditure table)

Written 2026-12-02, before `meps_use.py` had ever been run on real data. Made with AI agents working in
MV2's name (MV2, Munim, Inc.). No person has reviewed this plan.

## Question
Does `meps_use` 0.1.0 (built on `meps_est` and `meps_by`, standard-library Python) reproduce every
person-level cell of AHRQ's official 2022 MEPS-HC use-and-expenditure summary table
(github.com/HHS-AHRQ/MEPS-summary-tables, `formatted_tables/hc_use/DY2022.csv`, made by AHRQ in R with
the survey package) to the same tolerances as the insurance-table check (meps-st22)?

## What was already seen (exposure, stated in full)
- AHRQ's R code for this table was read on 2026-11-28 through summaries (run_use.R, add_subgrps.R,
  use1_POP_EXP0.R, functions_format.R), and again in part on 2026-12-02 (use1_POP_EXP0.R, dsgn_use.R).
- A structure probe on 2026-11-28 recorded the CSV's header, its row/column variables and levels, the
  count of rows per (statistic, row variable, column variable), one example row per such key, and every
  row whose row variable is `ind` with column `ind`, `sop` or `event`. So these national cells were
  seen before this plan: totPOP, pctEXP, totEXP, meanEXP0 and meanEXP for the whole population (all
  matched `meps_by` on that day to about 1e-15), and the six national sop cells of every statistic
  (all six totEXP sop totals matched the probe's own sums). The sample-size conventions written into
  `meps_use` (cell count for demographic cells, count with a positive amount for sop cells) come from
  those national rows. **No subgroup cell (any row other than Total) was compared before this plan.**
- The 2022 full-year file was read by the probe for the payment-source columns only.

## Method
`test_validate_use22.py` downloads HC-243 (data and SAS layout) from meps.ahrq.gov and the CSV above,
builds every cell `meps_use` can define (statistics totPOP, pctEXP, totEXP, meanEXP0, meanEXP; every
pair of ind, agegrps, region, married, race, sex, poverty, health, mnhlth, education, employed,
insurance, with "All persons" margins; and source of payment against each of them), and compares each
published, unsuppressed row: value to a relative 1e-8, SE to a relative 1e-6, sample size exactly.
Rows for event type, totEVT, meanEVT, avgEVT and medEXP are not attempted and are counted.

## Predictions (each is one test; frozen)
| Id | Prediction |
|---|---|
| G1 | both downloads succeed and the 2022 SAS layout contains every column `meps_use.columns(2022)` names |
| P1 | the five national cells (ind x ind: totPOP, pctEXP, totEXP, meanEXP0, meanEXP) match in value and SE, n = 21,747 each (**not blind**: seen 2026-11-28) |
| P2 | demographic part: >= 99% of compared rows match in value |
| P3 | demographic part: >= 99% match in SE |
| P4 | demographic part: >= 99% of rows with a sample size match it exactly |
| P5 | sop part: >= 95% of compared rows match in value, >= 95% in SE and >= 95% in sample size (lower bar: the sop conventions were inferred from national rows only) |
| P6 | AHRQ's disclosure rule as `meps_use.suppressed` writes it agrees with which rows AHRQ left blank on >= 95% of attempted rows |
| P7 | the asterisk equals "se/value > 0.30" on >= 95% of compared rows with a positive value |
| P8 | the whole check (read, compute, compare) takes under 10 minutes |
| C1 | no attempted, unsuppressed row lacks a computed cell (count of "missing" = 0) |

## Decision rule
If G1 and P1-P4 hold, the README states the use-table result with its exact counts (taken from the
companion count probe, since a passing test prints nothing) and `meps_use` is offered through the MCP
server for these statistics. If P2-P4 fail, the failing rows are listed in the grade, the cause is found
and fixed openly, and any fix is re-tested as a new, separately labelled run (not blind). P5-P7 failing
narrows the claim to the demographic part.

## Limits known in advance
One table, one year, and only the person-level statistics. The definitions of education and employment
follow AHRQ's code as read through summaries, so a mismatch there may be a reading error rather than
an estimator error. Memory use is not measured.
