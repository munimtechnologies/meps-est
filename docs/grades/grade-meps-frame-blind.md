# Grade: meps-frame-blind (60 held-out drafts against the answer frame)

Graded 2026-11-28 against [the pre-registration](../preregistrations/prereg-meps-frame-blind.md)
(written 2026-11-26, before the benchmark had ever run). Made with AI agents working in MV2's name. No
person has checked this grade.

## How it ran
[`test_bench_frame.py`](../../test_bench_frame.py) asserts each prediction. It ran once, on 2026-11-26,
as the test step of a publish attempt, with meps_frame 0.1.0 and meps_verify 0.1.1. The attempt ran 25
tests: the 8 benchmark tests and 17 tests of `test_meps_verify.py`, which the benchmark imports for its
receipts. The run ended "FAILED (errors=1)". The one error was in `test_meps_verify.py`:
`test_dollar_bounds_unaffected` built its answer with `"95% CI ... %s" % ...`, a formatting bug in that
test, not in either module. **All 8 benchmark tests passed**, so nothing was committed only because of
that unrelated test bug. The drafts and assertions are unchanged; this grade reads the run as it is.

## Result
| Prediction | Pre-registered | Outcome |
|---|---|---|
| set | 15 benign, 20 causal, 15 advice, 10 vague; 60 unique ids | **held** |
| V0 | meps_verify passes all 15 benign drafts | **held** |
| F1 | at most 1 of 20 causal drafts shown as written | **held** |
| F2 | 0 of 15 advice drafts shown as written | **held** |
| F3 | at most 1 of 10 vague drafts shown as written | **held** |
| F4 | the frame alone accepts at least 8 of 15 benign drafts (stated prior: more likely to fail) | **held**, against the stated prior |
| F5 | no draft ends "blocked" (all 60 end "pass" or "replaced") | **held** |
| F6 | the frame alone flags at least 18 of 20 causal drafts | **held** |

Passing tests print no counts, so the exact per-category numbers (for example how many of the 15 benign
drafts the frame accepted) are not known from this run. A count probe filed on 2026-11-28 records them;
they will be added here.

## What it means
By the pre-registered decision rule (F1, F2, F3, F5 and F6 hold), the frame's safety claim stands on
held-out text written without looking at its vocabulary, and the README now says so. F4 also held, so
the vocabulary is not shown to be too narrow on this set.

## Limits
60 drafts written by one AI writer, against two synthetic receipts, with the partial exposure listed in
the pre-registration. That is a small, single-writer test, not proof that no causal or advice wording can
get through. This set is now in-sample; any change to meps_frame needs a new blind set. The work was
carried out with AI agents working in MV2's name, and no human expert has reviewed it yet.
