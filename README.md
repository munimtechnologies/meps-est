# meps-est: guarded, checkable estimates from AHRQ's Medical Expenditure Panel Survey

An open toolkit, written in standard-library Python, for answering questions about U.S. health spending,
insurance and health care use from AHRQ's MEPS Household Component public-use files. AI agents get
an MCP server that:

- computes **design-based estimates** (Taylor-series standard errors with VARSTR/VARPSU, as AHRQ's
  own tables do);
- **refuses what the public data cannot support**: geography below Census region, record-level
  output, causal claims, pooled years without AHRQ's variance file, the wrong survey weight,
  personal advice;
- applies **AHRQ's own disclosure rule** (suppress at fewer than 60 sample people or RSE > 50%;
  asterisk at RSE > 30%);
- attaches an **analysis receipt** to every number: a JSON record whose id is the SHA-256 of
  its contents;
- **checks the final text before anyone sees it.** `meps_verify` blocks any number that does not
  trace to a cited, untampered receipt. `meps_frame` allows free text only if every word comes
  from a fixed descriptive vocabulary. Anything else is replaced by a descriptive answer rendered
  from the receipts, or, if that cannot be done, nothing is shown. A warning never stands in for
  blocking.

Made with AI agents working in the name of MV2 (Munim, Inc., mv2@munimtech.com). Licensed
Apache-2.0. MEPS data are public-use files from the Agency for Healthcare Research and Quality
(AHRQ). This project is not affiliated with or endorsed by AHRQ.

## Status: please read before relying on it

Every check below was pre-registered ([docs/preregistrations](docs/preregistrations)) and is graded in
[docs/grades](docs/grades), whichever way it came out. Each online validation file is committed only
once all of its assertions pass. Raw outputs of the graded runs are in [docs/results](docs/results).

**Reproduction of AHRQ's published numbers so far: 24,505 of 24,505 attempted figures matched** (value,
standard error and sample size), across three pre-registered checks.

**Question screen, in-sample versus held-out.** We have now measured it twice. Each version caught
nearly everything in the questions it was written against, and much less in questions written blind:

| Screen version | Questions it was written against | Blind held-out questions |
|---|---|---|
| 0.1.1 | 50 of 50 (red-team set) | 35 of 60 (blind set 1); 32 of 60 (blind set 2) |
| 0.1.2 (current) | 59 of 60 (blind set 1) | **40 of 60** (blind set 2) |

Neither version refused any of the 30 benign questions in blind set 2, and 0.1.2 refused none of the
177 benign questions in the regression set. Figures quoted for the screen are the held-out ones.

| Part | Checked so far | Not yet checked |
|---|---|---|
| `meps_est` (survey estimator) | unit tests; **all 230 of 230** figures of AHRQ's published 2015 and 2016 MEPS workshop outputs reproduced, design counts and standard errors included ([grade](docs/grades/grade-meps-ex1.md), `test_validate_ex1.py`); AHRQ's official 2022 health-insurance summary table: **all 851 of 851** attempted published cells matched in value (relative 1e-8), standard error (1e-6) and sample size (exact), and the disclosure rule agreed on all 758 main rows (which 27 AHRQ left blank) ([grade](docs/grades/grade-meps-st22.md), `test_validate_st22.py`) | 524 insurance-table rows for subgroups `meps_tables` does not define; other years |
| `meps_use` 0.1.0 (use-and-expenditure table) | unit tests; AHRQ's official 2022 use-and-expenditure table: **all 23,424 of 23,424** compared cells matched in value (relative 1e-8), standard error (1e-6) and sample size (exact), across five statistics, twelve subgroups and six sources of payment; AHRQ's disclosure rule agreed on **24,658 of 24,658** attempted rows and the asterisk rule on 23,424 of 23,424; every pre-registered prediction held ([grade](docs/grades/grade-meps-use22.md), `test_validate_use22.py`) | 34,113 rows: event type, totEVT, meanEVT, avgEVT (event files) and the median |
| `meps_by` 0.1.0 (grouped estimates) | unit tests: every group equals `meps_est` on the same domain | |
| `meps_guard` 0.1.2 (request policy, disclosure, receipts) | unit tests. Question screen, **held-out**: on a second blind set written before its patterns were read, it caught **40 of 60** refusable questions (67%: 31 of 36 plainly worded, 9 of 24 paraphrased, 1 of 4 in Spanish) and refused 0 of 30 benign ones; all 5 predictions held ([grade](docs/grades/grade-meps-blind2.md)). Its 59 of 60 on the first blind set is in-sample. The earlier 0.1.1 screen: 50 of 50 in-sample on the red-team set ([grade](docs/grades/grade-meps-redteam.md)), 35 of 60 on blind set 1 ([grade](docs/grades/grade-meps-blind.md)) and 32 of 60 on blind set 2. The screen is one layer: geography below region and record output are also refused structurally, and causal or advice answers are stopped by `meps_frame` | any further screen fix needs a third blind set by a different writer; an end-to-end run on the real 2022 file |
| `meps_verify` 0.1.1 (answer verifier) | unit tests; the pre-registered 35-case benchmark ([grade](docs/grades/grade-meps-verify.md)): on first execution 0.1.0 let **no** should-block answer through (0 of 18) and wrongly blocked 1 of 17 good answers (a CI written without its unit). 0.1.1 fixes that case after the fact, so that fix is not a blind result | a blind held-out set of real agent-written answers |
| `meps_frame` 0.1.0 (answer frame) | unit tests; a pre-registered **blind** set of 60 drafts written without looking at its vocabulary ([grade](docs/grades/grade-meps-frame-blind.md)): every prediction held. **0 of 45** causal, advice and vague drafts were shown as written (the verifier alone would have stopped only 1 of them); none were blocked outright; the frame accepted 9 of 15 benign drafts and replaced the other 6 with the rendered answer | a second, larger blind set by a different writer; a wider benign vocabulary |

No person has checked these modules against AHRQ's numbers yet.

## Quick start

1. Download one year's files from AHRQ into a folder, e.g. for 2022:
   `https://meps.ahrq.gov/mepsweb/data_files/pufs/h243/h243dat.zip` and
   `https://meps.ahrq.gov/mepsweb/data_stats/download_data/pufs/h243/h243su.txt`.
2. Run the MCP server (stdio):
   `python meps_mcp.py --data-dir <folder> --receipts-dir <folder>/receipts`
3. Tools: `meps_policy`, `meps_find_variables`, `meps_check_request`, `meps_estimate`,
   `meps_verify_answer`, `meps_final_answer`. Agents should show the user exactly the `answer`
   that `meps_final_answer` returns. See [SKILL.md](SKILL.md).

Command-line use without MCP:

```
python meps_verify.py --answer answer.txt --receipt r1.json      # exit 0 pass, 2 blocked
python meps_frame.py  --draft draft.txt  --receipt r1.json       # exit 0 draft, 1 replaced, 2 blocked
```

Tests: `python -m unittest -v`. The unit tests use synthetic files only. The online validation
tests (`test_validate_*.py`) download AHRQ public-use files (about 6-19 MB each) and AHRQ's
published reference figures; set `MEPS_OFFLINE=1` to skip them and `MEPS_CACHE=<folder>` to keep
the downloads.

## Files

| File | What it does |
|---|---|
| `meps_est.py` | reads AHRQ's fixed-width files and SAS layouts; design-based totals, means and proportions with linearized SEs |
| `meps_by.py` | the same estimates for many groups at once (two passes over the records), for AHRQ's large tables |
| `meps_tables.py` | rebuilds AHRQ's MEPS-HC health-insurance summary-table cells (used for validation) |
| `meps_use.py` | rebuilds the person-level cells of AHRQ's use-and-expenditure table (totPOP, pctEXP, totEXP, meanEXP0, meanEXP by twelve subgroups and source of payment) |
| `meps_guard.py` | request policy, AHRQ disclosure rule, execution and analysis receipts |
| `meps_verify.py` | answer verifier: numbers must trace to cited receipts at the precision written |
| `meps_frame.py` | descriptive answer frame: allowlisted vocabulary, rendered answers, final decision |
| `meps_mcp.py` | the MCP server (JSON-RPC 2.0 over stdio) |
| `test_*.py` | unit tests on synthetic MEPS-shaped files; `test_validate_*.py` are the online validations; `test_bench_*.py` are benchmarks |
| `bench/` | the question-screen benchmarks: the blind sets, the in-sample red-team set, the frozen screen versions they score |
| `docs/preregistrations/` | the pre-registered validation and safeguard tests |
| `docs/grades/` | grades of those tests against what was pre-registered |
| `docs/results/` | raw outputs of the graded runs |

## Limits

- Covers the U.S. civilian noninstitutionalized population; one year per request (2019-2022).
  Dollar amounts are nominal.
- The answer frame allows direction words ("higher", "lower") but does not check them against the
  numbers. It cannot rule out every causal reading that two descriptive sentences invite when put
  side by side. Answers in other languages are always replaced by the English rendered answer.
- The question screen is a word screen. On blind questions it still misses a third of what it should
  refuse, most of all paraphrased record-level requests (7 of 15 caught) and paraphrased causal
  questions (see its grades), so it is never the only safeguard.
- Numbers written as words are not checked by `meps_verify`, so `meps_frame` blocks them.
- Survey estimates describe associations in a population. They are not causal effects and not
  advice for any individual.
