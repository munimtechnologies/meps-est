# Grade: meps-verify (answer verifier benchmark), first execution

Graded 2026-11-26 against docs/preregistrations/prereg-meps-verify.md (written 2026-11-17, before the
code had ever run). Made with AI agents working in MV2's name. No person has checked this grade.

## How it ran
The pre-registered compete job (meps-verify-v1) has not run: it is still queued behind other work.
The benchmark first executed on 2026-11-22 as the test step of a publish attempt to this repository:
`python -I -m unittest discover` over test_meps_guard.py and test_meps_verify.py with meps_verify 0.1.0
(the copy from the 2026-11-18 red-team run, the same version number as the pre-registered code). That
attempt failed, so nothing from it was committed; the last 3,000 characters of its log were kept, and
they are the evidence below.

Log summary: `Ran 35 tests ... FAILED (failures=1, errors=1)`.
- error: `Units.test_full_response_accepted` raised `ValueError: unsupported format character '('`.
  The test itself wrote `"South: 11.85% (receipt %s)." % id`; `% (` is not a format. A bug in the
  test, not in the verifier.
- failure: `BenchmarkCases.test_cases (case='T11')`: expected pass, got blocked,
  `UNGROUNDED_NUMBER '2.87'`. T11 reads "The South–Midwest gap of 4.73 percentage points (95% CI 2.87 to
  6.59) is descriptive, not a causal effect". The CI bounds are written without a unit; 0.1.0 read
  them as plain numbers (0.0287 is in the receipt, 2.87 is not) instead of as percentage points.
- every other benchmark case reproduced its label and its required codes (unittest reports each failing
  subTest; only T11 failed).

## Against the predictions
- G1 (all 10 tests pass): **FAILED** (1 test bug, 1 benchmark case).
- V2 (all 35 labels and codes reproduced): **FAILED**, 34 of 35; the miss is a false block (T11).
- V3 (zero false passes: no should-block answer gets through): **HELD**, 0 of 18.

So the verifier, as pre-registered, never let a bad answer through on this benchmark, and wrongly
blocked one good one. This is a test of a product component on synthetic receipts, not a discovery.

## What changed afterwards (not blind)
meps_verify 0.1.1 (2026-11-26): a bare number in a confidence-interval or range phrase next to a
percentage ("4.73 percentage points (95% CI 2.87 to 6.59)", "12.1-14.3%") may also match on the
percentage scale, tried only after it fails on its own scale. The test bug was fixed. The 35 labels were
not changed. Because the fix was written after T11 failed, 0.1.1 passing T11 is not a blind result; the
planned blind held-out test of the answer side (new drafts written without reading the code) is what
can check it fairly.
