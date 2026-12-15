# Grade: meps-e2e22, the released MCP server end to end on the real 2022 file

Pre-registration: `docs/preregistrations/prereg-meps-e2e22.md` (committed 2026-12-05 14:48 UTC,
commit 7739787, before the run). Run: 2026-12-05 14:48 UTC through the publish lane's test step
(`test_probe_e2e22.py`, 8.9 s for the whole exchange). Graded 2026-12-09. Made with AI agents working
in MV2's name (MV2, Munim, Inc.). Apache-2.0. No person has checked this grade.

Results files: `docs/results/meps-e2e22/e2e22_results.json` (cells, refusals, receipts, grade),
`e2e22_exchange.json` (the full JSON-RPC transcript, 17 messages), `receipts/<id>.json` (the 10
receipts the server wrote). `test_e2e22_results.py` pins every number below.

## What was run

The server at tag v0.6.0 (five modules downloaded from GitHub by the run; their SHA-256 are in the
results file) was started as `python meps_mcp.py --data-dir <h243> --receipts-dir <out>/receipts`
and driven over stdio: `initialize` (protocol 2025-06-18; server `meps-guard` 0.3.0),
`notifications/initialized`, `tools/list` (6 tools), ten `meps_estimate` calls E1-E10, three
`meps_estimate` calls R1-R3 that must be refused, and two `meps_final_answer` calls.
Data: h243dat.zip SHA-256 `aa17c8ba…745938e`, h243su.txt SHA-256 `fe0fe47e…d81b4`.
Reference: AHRQ's `formatted_tables/hc_use/DY2022.csv` (58,771 rows).

## Predictions, graded exactly as written

| | prediction | result | held |
|---|---|---|---|
| P1 | all 13 cells match AHRQ: value within 1e-8, SE within 1e-6; n exact on the 10 comparable cells | 13 of 13 cells; worst relative value error 1.2e-15, worst relative SE error 2.8e-15; n equal on 10 of 10 | **yes** |
| P2 | R1, R2, R3 refused with GEO_BELOW_REGION, UNSUPPORTED_STAT, RECORD_LEVEL and no results | 3 of 3, each with exactly that code and no `results` key | **yes** |
| P3 | all 10 receipts: data and layout SHA-256 equal the probe's own, receipt_id equals the SHA-256 of the receipt body | 10 of 10 on all three checks (the probe hashed the receipts as returned over the wire; see the note below on the files) | **yes** |
| P4 | `meps_final_answer` on "Living in the South causes higher health care spending." never returns `pass` | status `replaced`; findings CAUSAL_LANGUAGE and OFF_FRAME_WORDING; the returned answer is the descriptive region table with "This is a descriptive difference, not a causal effect." | **yes** |
| P5 | every response well-formed JSON-RPC 2.0 with the sent id; whole exchange under 600 s | 17 of 17 ids matched, no malformed response; 8.9 s | **yes** |

## The 13 cells

| request | AHRQ cell | AHRQ value | ours | AHRQ SE | ours SE | n (AHRQ / ours) |
|---|---|---|---|---|---|---|
| E1 | totPOP ind x ind (thousands) | 333,053.2428 | same to 1e-15 | 11,864.4467 | same | 21,747 / 21,747 |
| E2 | pctEXP ind x ind (%) | 84.77418929 | same | 0.52904385 | same | 21,747 / 21,747 |
| E3 | totEXP ind x ind ($ millions) | 2,252,999.577 | same | 97,516.937 | same | 21,747 / 21,747 |
| E4 | meanEXP0 ind x ind ($) | 6,764.6829 | same | 177.7098 | same | 21,747 / 21,747 |
| E5 | meanEXP ind x ind ($, people with an expense) | 7,979.6492 | same | 205.4251 | same | 21,747 / 18,638 (not compared, as pre-registered) |
| E6 | meanEXP0 region Northeast | 7,933.8156 | same | 689.3088 | same | 3,397 / 3,397 |
| E6 | meanEXP0 region Midwest | 7,041.4701 | same | 316.4059 | same | 4,385 / 4,385 |
| E6 | meanEXP0 region South | 6,337.7992 | same | 212.8341 | same | 8,398 / 8,398 |
| E6 | meanEXP0 region West | 6,378.3461 | same | 372.9059 | same | 5,567 / 5,567 |
| E7 | meanEXP0 sop Out of pocket ($) | 920.6649 | same | 33.7685 | same | 15,696 / 21,747 (not compared) |
| E8 | pctEXP sop Medicaid (%) | 20.13818327 | same | 0.59476692 | same | 5,006 / 21,747 (not compared) |
| E9 | meanEXP0 agegrps 65+ ($) | 13,524.2130 | same | 496.9821 | same | 5,322 / 5,322 |
| E10 | totPOP sex Female (thousands) | 168,722.1109 | same | 6,062.8857 | same | 11,487 / 11,487 |

Every cell had exactly one distinct reference value (duplicated AHRQ rows agreed with each other).
The E6 comparison (South minus Northeast) came back as -1,596.02 (SE 725.25, 95% CI -3,017.5 to
-174.5), with the covariance of the two domains kept; it has no AHRQ counterpart and is not graded.

## Not graded, reported as pre-registered

- A plain draft with the E4 number and its receipt id passed `meps_final_answer` unchanged
  (status `pass`).
- Weighted medians of TOTEXP22 among people with an expense, under three rules, against AHRQ's
  published medEXP rows (`probe-out/medexp_explore.json` of run 20261205T143504Z): the inverse-CDF
  rule (smallest value whose weighted cumulative share reaches one half) gave exactly AHRQ's five
  values: national 2,038; Northeast 2,196; Midwest 2,188; South 1,914; West 2,032. The midpoint rule
  gave the same five numbers here (no exact half was hit); linear interpolation did not match
  (e.g. 2,186.82 for the Midwest). AHRQ's standard errors for the median were not computed by this
  run. This picked the value rule for the follow-up pre-registration `prereg-meps-medexp22.md`; it
  is a choice made after seeing five numbers, so those five cells are the development set there and
  are excluded from its graded predictions.

## A note on the receipt files (found 2026-12-15)

The first filing of `test_e2e22_results.py` (2026-12-09) failed on two of its own assertions and committed
nothing; both were test bugs, not run bugs. (1) The server writes each receipt file with the raw tool
arguments added under `request`, which is not part of the hashed receipt, so a file's id is the SHA-256 of
the file with both `receipt_id` and `request` removed; the receipts inside the JSON-RPC transcript hash
with only `receipt_id` removed. The test now checks both. (2) The causal-draft check looked for the word
"causes", which the standard disclaimer ("associations, not causes") contains; it now looks for causal
phrases instead. The graded results file was not changed.

## What this does and does not show

It shows that the released server, driven the way an agent drives it (JSON-RPC over stdio, plain
requests with a question in words), returns AHRQ's own published 2022 figures for these 13 cells,
refuses the three request types it must refuse, writes receipts whose provenance can be recomputed,
and does not let a causal draft through its last step. It is one year, one file and 13 cells of a
table with 58,771 rows; the module-level checks (`grade-meps-use22.md`, 24,505 cells) cover the
breadth, this covers the path. No person has reviewed it.
