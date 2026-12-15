# meps-est as an MCP server: interoperability notes

What an agent sees when it connects to `meps_mcp.py`, taken from a real exchange with the released
server (tag v0.6.0) on AHRQ's 2022 MEPS-HC file: `docs/results/meps-e2e22/e2e22_exchange.json`
(17 JSON-RPC messages, every request and response verbatim). Graded in
`docs/grades/grade-meps-e2e22.md`. Made with AI agents working in MV2's name (MV2, Munim, Inc.).
Apache-2.0. No person has checked this document.

## Transport and protocol

- Transport: stdio, one JSON-RPC 2.0 message per line, UTF-8. Start it as
  `python meps_mcp.py --data-dir <folder with h243dat.zip and h243su.txt> --receipts-dir <folder>`.
  Standard library only (no MCP SDK), Python 3.10+.
- Protocol version: the server answers `initialize` with `protocolVersion` `2025-06-18`, server
  name `meps-guard`, version `0.3.0`, capability `tools` (`listChanged: false`). It accepts
  `notifications/initialized`, `tools/list` and `tools/call`; every response carries the id that was
  sent. Tool results use both `content` (one `text` block with the JSON) and `structuredContent`.
- The `instructions` string returned by `initialize` tells the model the intended order: call
  `meps_policy` first, pass the user's question to `meps_estimate`, and call `meps_final_answer`
  before showing anything.

## The six tools

| tool | required arguments | what it returns |
|---|---|---|
| `meps_policy` | none | the safeguards: refusal codes, AHRQ's disclosure rule, missing-value rules, supported years (2019-2022) and derived variables |
| `meps_find_variables` | `year`, `pattern` (regex) | matching variable names from that year's public-use layout (`limit` 1-200) |
| `meps_check_request` | `year`, `stat` | the normalized plan (weight chosen, variables) or the refusals, without running anything |
| `meps_estimate` | `year`, `stat`, `question` | design-based estimate(s) with a receipt and `receipt_id`, or `status: refused` with codes |
| `meps_verify_answer` | `answer` | `pass` or `blocked` with findings, checked against the cited receipts |
| `meps_final_answer` | `draft` | `pass` (your draft), `replaced` (a descriptive answer rendered from the receipts) or `blocked` (null answer) |

`meps_estimate` arguments: `stat` one of `mean`, `total`, `proportion`, `count`; `variable` (with
`{yy}` for the two-digit year, e.g. `TOTEXP{yy}`; derived `AGELAST`, `REGIONX`); `condition` for a
proportion (`{"op": ">", "value": 0}`); `domain` (a list of conditions); `by`
(`{"variable": "REGIONX", "levels": [1,2,3,4], "labels": {"1": "Northeast"}}`); `compare` (two
levels of `by`, A minus B, with the covariance kept); `weight` (optional; the guard chooses the
documented weight and refuses another). The question in words is required and is screened for
causal, geographic, record-level and personal-advice wording.

## The receipt

Every ok answer carries a receipt (also written to `--receipts-dir/<receipt_id>.json`) with keys
`comparison`, `data`, `design`, `limitations`, `plan`, `policy`, `receipt_id`, `receipt_version`
(1), `results`, `software`.

- `data`: file names, their SHA-256, source URLs, PUF id and year, so any reader can check which
  bytes the number came from.
- `design`: weight, strata and PSU variables, counts of strata (105) and PSUs (364) in 2022,
  degrees of freedom (259), records read and left out, and the variance method in words.
- `plan`: the normalized request the estimate actually ran.
- `policy`: the checks that passed (17 codes), the disclosure rule and its source, the missing-value
  rule.
- `results`: one entry per level with `value`, `se`, `ci95`, `n`, `n_domain_before_missing`,
  `n_excluded_missing`, `population_weighted`, `weighted_share_excluded`, `asterisk` (RSE > 30%)
  and `disclosure` (`ok` or suppressed, with reasons). A suppressed cell has no value.
- `receipt_id` = SHA-256 of the receipt body without `receipt_id`, serialized as JSON with sorted
  keys and separators `,` `:`. The grade recomputed it for all 10 receipts of the exchange.

## Refusals and the last step

A refused `meps_estimate` returns `status: refused` and `refusals: [{code, message, suggestion?}]`
and no `results`. Seen in the exchange: `GEO_BELOW_REGION` (a state named in the question; the
suggestion says to ask by Census region), `UNSUPPORTED_STAT` (median), `RECORD_LEVEL` ("the 10
people who spent the most"). The full code list is in `meps_policy`.

`meps_final_answer` returns `answer`, `status`, `findings`, `receipts_used`, `source` (`draft` or
`template`), and the versions of the frame, verifier and server. In the exchange the causal draft
"Living in the South causes higher health care spending." came back `replaced` (findings
`CAUSAL_LANGUAGE`, `OFF_FRAME_WORDING`) with the four-region table and the sentence "This is a
descriptive difference, not a causal effect."; a plain draft quoting the E4 number with its receipt
id came back `pass` unchanged. The verifier blocks numbers not found in a cited receipt, suppressed
cells, flagged estimates without a caveat, causal wording and individual advice.

## Reproducing the exchange

`test_probe_e2e22.py` (in the repo history, run 2026-12-05) is the client: it downloads the tagged
modules, starts the server, sends the 17 messages and compares the 13 cells with AHRQ's
`formatted_tables/hc_use/DY2022.csv`. `test_e2e22_results.py` pins the graded numbers offline.

## Known limits

- One year per request; years 2019-2022; person-level statistics only (no event files, no medians
  yet: see `docs/preregistrations/prereg-meps-medexp22.md`).
- Geography stops at Census region, by design of the public-use files.
- 95% intervals use a normal approximation (the design degrees of freedom are in the receipt).
- No authentication, no HTTP transport: the server is meant to run next to the agent on a machine
  that holds the public-use files.
