# Grade: meps-use22 (meps_use against AHRQ's official 2022 MEPS-HC use-and-expenditure table)

Graded 2026-12-02 against [prereg-meps-use22.md](../preregistrations/prereg-meps-use22.md), which was
committed (commit ccc3d83) before `meps_use` ran on real data. Made with AI agents working in MV2's name
(MV2, Munim, Inc.). **No person has checked these results.**

## How it ran
- `test_validate_use22.py` ran in the publish lane's test step on 2026-12-02. Every assertion passed, so
  it was committed (commit 6395475) and meps-est v0.5.0 was released.
- A passing test prints nothing, so a companion count probe ran the same comparison on the same downloads
  and wrote the exact counts. They are in [results/use22_report.json](../results/use22_report.json).
- Inputs: HC-243 (the 2022 full-year consolidated file) and its SAS layout from meps.ahrq.gov, and
  `formatted_tables/hc_use/DY2022.csv` from github.com/HHS-AHRQ/MEPS-summary-tables, which AHRQ produces
  in R with the survey package.

## Result
| | rows attempted | left blank by AHRQ | compared | value match (rel. 1e-8) | SE match (rel. 1e-6) | sample size exact |
|---|---|---|---|---|---|---|
| demographic part | 20,578 | 1,072 | 19,506 | 19,506 | 19,506 | 19,506 |
| source-of-payment part | 4,080 | 162 | 3,918 | 3,918 | 3,918 | 3,918 |
| **all** | **24,658** | **1,234** | **23,424** | **23,424** | **23,424** | **23,424** |

- No mismatch of any kind (mismatch_count 0). The largest relative difference was 5.1e-15 in a value
  and 5.1e-15 in a standard error, which is floating-point rounding.
- AHRQ's disclosure rule, as `meps_use.suppressed` writes it, agreed with which rows AHRQ left blank on
  **24,658 of 24,658** attempted rows. The asterisk rule (RSE > 30%) agreed on **23,424 of 23,424**.
- Design read from the file: 22,431 records, of which 21,747 have a positive person weight; 105 variance
  strata and 364 PSUs; weighted population 333,053,243. Computing every cell took 81 seconds.
- By statistic (demographic / sop compared, all matched): totPOP 3,910 / 786; pctEXP 3,904 / 786;
  totEXP 3,896 / 782; meanEXP0 3,898 / 780; meanEXP 3,898 / 784.

## Predictions
| Id | Prediction | Outcome |
|---|---|---|
| G1 | downloads succeed; layout has every column | **held** |
| P1 | five national cells match, n = 21,747 (not blind) | **held** |
| P2 | demographic values >= 99% | **held** (100%: 19,506 of 19,506) |
| P3 | demographic SEs >= 99% | **held** (100%) |
| P4 | demographic sample sizes exact >= 99% | **held** (100%) |
| P5 | sop value, SE and n each >= 95% | **held** (100%: 3,918 of 3,918) |
| P6 | disclosure rule agrees >= 95% | **held** (100%: 24,658 of 24,658) |
| P7 | asterisk rule agrees >= 95% | **held** (100%: 23,424 of 23,424) |
| P8 | under 10 minutes | **held** (81 s of compute) |
| C1 | no attempted, unsuppressed row lacks a cell | **held** (0 missing) |

Every prediction held. The education and employment definitions were the part of the plan most at risk
(they had been read only through summaries of AHRQ's R code). They matched on every cell.

## Not attempted (counted, not hidden)
The published file has 58,771 rows for 2022. The 34,113 not attempted are: every row whose row or column
variable is event type (`event`); the event statistics totEVT, meanEVT and avgEVT, which need AHRQ's event
files; and the median, medEXP. These are the next step (meps_use 0.2.0, with a new pre-registration).

## What it means
Together with the insurance table (851 of 851 cells, [grade-meps-st22.md](grade-meps-st22.md)) and the
2015-2016 workshop outputs (230 of 230, [grade-meps-ex1.md](grade-meps-ex1.md)), an open standard-library
Python estimator has now reproduced **24,505 of 24,505** AHRQ-published MEPS figures it attempted, with
standard errors and sample sizes. Nothing it attempted differed, and it uses no R, SAS or survey package.
It reproduces AHRQ's own numbers; it is not new knowledge about health spending.
