# Grade: meps-medexp22, AHRQ's median expenditure (medEXP) and its standard error

Pre-registration: `docs/preregistrations/prereg-meps-medexp22.md` (committed 2026-12-09 09:02 UTC, commit
5e5511b, before the run). Run: 2026-12-09 through the publish lane's test step (`test_probe_medexp22.py`,
56.5 s including the downloads; the probe deliberately fails so it commits nothing). Graded 2026-12-15.
Made with AI agents working in MV2's name (MV2, Munim, Inc.). Apache-2.0. No person has checked this grade.

Results file: `docs/results/meps-medexp22/medexp22_results.json` (every cell, every variant on the
development cells, the grade). `test_medexp22_results.py` pins the numbers below. The rule is implemented in
`meps_median.py` with unit tests (`test_meps_median.py`).

## What was run

The four v0.6.0 modules (SHA-256 in the results file) read AHRQ's real 2022 full-year file (h243dat.zip
SHA-256 `aa17c8ba…745938e`) and built the Taylor-series design (21,747 people with a positive weight, 364
PSUs, 105 strata, full-design df 259). Reference: AHRQ's `formatted_tables/hc_use/DY2022.csv` (58,771 rows,
6,579 of them `medEXP`). Value rule: smallest amount whose weighted cumulative share reaches one half.
SE: twelve fixed Woodruff-type variants on the five development cells; the first variant (in the
pre-registered order) matching all five became the chosen rule and was run on the held-out cells.

## Development set (not graded): the rule is unique

| cell | AHRQ value | ours | AHRQ SE | variants (of 12) matching its SE to 1e-6 |
|---|---|---|---|---|
| National | 2,038 | 2,038 | 50.5290 | 8 |
| Northeast | 2,196 | 2,196 | 132.7466 | 4 (all with the group df) |
| Midwest | 2,188 | 2,188 | 128.8133 | 1 |
| South | 1,914 | 1,914 | 79.1051 | 3 |
| West | 2,032 | 2,032 | 103.3726 | 1 |

Only `le|phat|tgroup` matches all five: indicator x <= median, interval centred on the observed share, t
quantile with the group's own df (PSUs present minus strata present). The Midwest and West cells alone rule
out the other eleven. This matches the documented behaviour of R's `survey::svyquantile` (Woodruff
interval, `degf` of the subset design).

## Predictions, graded exactly as written

| | prediction | result | held |
|---|---|---|---|
| P1 | at least one variant matches AHRQ's SE (1e-6) on all five development cells | one: `le|phat|tgroup` | **yes** |
| P2 | held-out one-way cells: every value within 1e-8, at least 99% of SE within 1e-6 | 52 of 52 published cells: values exact (relative error 0), SE worst relative error 2.5e-14 | **yes** |
| P3 | the five source-of-payment cells (not "Any source") match in value and SE | 5 of 5; SE worst relative error 9.5e-15 | **yes** |
| P4 | two-way cells computed in the time budget (graded if at least 100): every value within 1e-8, at least 99% of SE within 1e-6 | 1,313 of 1,313 planned cells computed; 1,183 published (130 suppressed or blank, skipped as pre-registered); 1,183 of 1,183 values exact and 1,183 of 1,183 SE within 2.8e-14 | **yes** |

In total 1,240 held-out cells (52 + 5 + 1,183) match in value exactly and in SE to better than 1e-13, with
a rule chosen on five other cells.

## Not graded, reported

- The sample size column was not part of the pre-registration and is not claimed. For the demographic
  cells AHRQ's `sample_size` is the number of people in the demographic group (for example 21,747 for the
  national cell), while the probe's `ours_n` counts the people with an expense (18,638 nationally), so the
  two differ by construction. For source-of-payment cells they agree (the "Any source" row has 18,638 in both).
- Not covered: the event-type rows (7 more files), other years, and domains with fewer than 2 PSUs. The
  rule was found and tested on one year of one survey.

## What this does and does not show

It shows that AHRQ's published median expenditure and its standard error, which the toolkit refused
(`UNSUPPORTED_STAT`), follow a fully specified rule that an open standard-library implementation reproduces
cell for cell on 1,240 cells beyond the five used to choose it. It does not show that the rule is the same
in other years or that the MCP server returns it yet; wiring it into `meps_estimate` is the next step. This is
re-deriving an agency's published numbers, not a new scientific result. No person has reviewed it.
