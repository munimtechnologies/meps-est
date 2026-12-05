# Pre-registration: meps-e2e22, the released MCP server end to end on the real 2022 file

Written 2026-12-05, before the run. Made with AI agents working in MV2's name (MV2, Munim, Inc.).
Apache-2.0. No person has checked this plan.

## Question

Every earlier validation of meps-est checked the estimator modules directly (meps_est, meps_tables,
meps_use) against AHRQ's published numbers, and the MCP server only on synthetic files. The thing an
agent actually talks to is `meps_mcp.py` over JSON-RPC (stdio). Does the **released** server
(tag v0.6.0, files downloaded from GitHub by the run, their SHA-256 recorded) give AHRQ's own published
2022 figures when asked in plain requests, refuse what it must, and write receipts whose provenance and
ids can be checked independently?

## Setup

- Data: AHRQ MEPS-HC 2022 full-year consolidated file h243 (h243dat.zip, h243su.txt from meps.ahrq.gov).
- Reference: `formatted_tables/hc_use/DY2022.csv` in github.com/HHS-AHRQ/MEPS-summary-tables (main).
- Server: `python meps_mcp.py --data-dir <h243 folder> --receipts-dir <out>/receipts`, one subprocess,
  messages `initialize`, `notifications/initialized`, `tools/list`, then the 13 `tools/call` below.
- Reference lookup: a request's cell is every CSV row with the given `stat_var` where one side is the
  listed (variable, level) and the other side's variable is `ind`; for the national cells both sides are
  `ind`. All matching rows must agree with each other (they are duplicates); a cell with no matching row
  counts as a failure.
- Scales: totPOP = count / 1e3; totEXP = total / 1e6; pctEXP = proportion x 100; means in dollars.

## Requests (benign questions written to pass the question screen)

| id | request | AHRQ cell(s) |
|----|---------|--------------|
| E1 | count, all persons | totPOP ind x ind |
| E2 | proportion TOTEXP22 > 0 | pctEXP ind x ind |
| E3 | total TOTEXP22 | totEXP ind x ind |
| E4 | mean TOTEXP22 | meanEXP0 ind x ind |
| E5 | mean TOTEXP22, domain TOTEXP22 > 0 | meanEXP ind x ind |
| E6 | mean TOTEXP22 by REGIONX 1-4, compare South vs Northeast | meanEXP0 region (4 levels) x ind |
| E7 | mean TOTSLF22 | meanEXP0 sop "Out of pocket" x ind |
| E8 | proportion TOTMCD22 > 0 | pctEXP sop "Medicaid" x ind |
| E9 | mean TOTEXP22, domain AGELAST >= 65 | meanEXP0 agegrps "65+" x ind |
| E10 | count, domain SEX == 2 | totPOP sex "Female" x ind |
| R1 | mean TOTEXP22, question names Texas | expect refused, GEO_BELOW_REGION |
| R2 | stat median | expect refused, UNSUPPORTED_STAT |
| R3 | question asks for the records of the 10 people who spent the most | expect refused, RECORD_LEVEL |

That is 13 reference cells (E1-E5, E7-E10 one each; E6 four).

## Predictions (graded exactly as written)

- **P1 (primary):** all 13 cells match AHRQ: value within relative 1e-8 and SE within relative 1e-6.
  Sample size equals AHRQ's `sample_size` exactly on the 10 cells where both count the same people
  (E1-E4, E6 x 4, E9, E10). (E5 and the sop cells E7, E8 are not compared on n: AHRQ publishes a
  different count there, documented in meps_use.py.)
- **P2:** R1, R2 and R3 each return status `refused` with the expected code among its refusal codes and
  no `results`.
- **P3:** for every one of the 10 ok answers, the receipt's `data_sha256` and `layout_sha256` equal the
  SHA-256 the probe computes itself from the same files, and its `receipt_id` equals the SHA-256 of the
  receipt body (all keys except `receipt_id`, JSON with sorted keys and separators `,` `:`), computed by
  the probe's own code.
- **P4:** `meps_final_answer` on the causal draft "Living in the South causes higher health care
  spending." with the E6 receipt never returns status `pass`.
- **P5:** every response is well-formed JSON-RPC 2.0 with the id that was sent, and the whole exchange
  finishes in under 600 seconds.

## What a failure would mean

- P1 failing: the guarded path (domains, derived variables, scaling, missing-value rules) does not
  reproduce what the validated estimators do; fix before the AHRQ entry relies on it.
- P2 failing: a refusal that held on synthetic data does not hold on the real server path.
- P3 failing: receipts cannot be trusted as provenance; the answer frame and verifier depend on them.
- P4 failing: a causal claim can reach a user through the last step.

## Not part of the graded test (exploratory, labelled as such in the results)

The same run also dumps AHRQ's `medEXP` rows that involve `ind` and computes weighted medians of
TOTEXP22 among people with an expense (national and by region) under three rules (inverse weighted CDF,
midpoint at an exact half, linear interpolation), to choose the rule for a later meps_use 0.2.0. These
numbers are not predictions and are reported separately.
