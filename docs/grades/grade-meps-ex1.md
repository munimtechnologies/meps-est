# Grade: meps-ex1 (meps_est against AHRQ's published 2015/2016 MEPS workshop outputs)

Graded 2026-11-28 against [the pre-registration](../preregistrations/prereg-meps-ex1.md) (written
2026-11-17, before any MEPS record was read). Made with AI agents working in MV2's name. No person has
checked this grade.

## How it ran
The compete-queue job meps-ex1-v1 never started (the shared queue kept research jobs first). The same
pre-registered predictions were therefore written as the online test
[`test_validate_ex1.py`](../../test_validate_ex1.py), one assertion per prediction, and run as the
test step of a publish attempt on 2026-11-26 (Windows, Python 3, standard library only). It downloaded
HC-192 (2016) and HC-181 (2015) and their SAS layouts from meps.ahrq.gov, recomputed AHRQ's workshop
Exercise 1a/1b figures with meps_est 0.1.0, and compared them with `reference_ex1.json` (the figures as
AHRQ printed them; tolerance half a unit in the last printed digit). The test file was committed only
because every assertion passed (commit e870943, 2026-11-26).

## Result
| Prediction | Pre-registered | Outcome |
|---|---|---|
| G1/G2 | unit tests pass; all fetches and both workshop runs succeed | **held** (setUpClass downloads and computes; any failure there fails every test) |
| P1 | 1a design figures (records 34655, used 33259, nonpositive 1396, pop 323141687) match | **held** |
| P2 | 1a: all 30 figure stats match | **held** |
| P3 | 1b design figures (records 35427, used 33893, nonpositive 1534, strata 165, PSUs 369, pop 321423251) match | **held** |
| P4 | 1b: every point estimate matches | **held** |
| P5 | 1b: every standard error matches | **held** |
| P6 | at least 98% of all compared stats match; 230 stats compared | **held**: P1-P5 each assert zero mismatches, and P6 asserts exactly 230 stats, so **230 of 230** matched |
| P7 | peak memory <= 1 GB and each workshop step < 5 minutes | time half **held**; memory not measured (untested) |

No transcription fixes were needed: the test compares against `reference_ex1.json` as written on
2026-11-17, and nothing in it was changed afterwards.

## What it means
An independent, standard-library Python implementation reproduces every figure of AHRQ's own SAS
workshop outputs for two years, design counts and Taylor-linearized standard errors included. By the
pre-registered decision rule, meps-est stays published and moves on to more tables and years.

## Limits
These are workshop exercises, rounded to the printed digits; the harder full-precision check is
[meps-st22](grade-meps-st22.md). Peak memory was not measured. The work was carried out with AI agents
working in MV2's name, and no human expert has reviewed it yet.
