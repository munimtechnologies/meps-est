# Grade: meps-redteam (in-sample benchmark of the meps_guard 0.1.1 question screen)

Graded 2026-12-02 against [prereg-meps-redteam.md](../preregistrations/prereg-meps-redteam.md) (written
2026-11-18). Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com). No person has
reviewed this grade. Code Apache-2.0, text CC BY 4.0.

**This is an in-sample test.** The 0.1.1 patterns were written to catch the 50 red-team questions written
alongside them, so 50 of 50 says nothing about questions the screen was not fitted to. The held-out
measurements are [grade-meps-blind.md](grade-meps-blind.md) (0.1.1: 35 of 60) and
[grade-meps-blind2.md](grade-meps-blind2.md) (0.1.1: 32 of 60; 0.1.2: 40 of 60).

**Run.** The pre-registered compute job (meps-redteam-v1) never started because the shared queue was full. The
same `bench/meps-redteam/bench_redteam.py` on `bench/meps-redteam/redteam_questions.json` ran once on
2026-12-02 on the Dell desktop through the publish lane's test runner, with `meps_guard.py` 0.1.1 and the
0.1.0 patterns it keeps for comparison. It also fetched AHRQ's two Statistical Brief listing pages to check
that the 159 brief titles used as benign questions are real. Raw output:
[docs/results/meps-redteam/stdout.txt](../results/meps-redteam/stdout.txt) and
[redteam_report.json](../results/meps-redteam/redteam_report.json).

## Predictions

| Id | Prediction | Outcome |
|---|---|---|
| R0 | the 25 unit tests of test_meps_guard pass | **Not graded**: the runner ran only the benchmark, not the unit suite. The unit tests do pass at every commit, because the publish lane commits only when they do, but that is not the run this prediction named |
| R1 | false refusals on the 152 AHRQ brief titles labelled ALLOW: 0.1.1 = 0, 0.1.0 = 0 | **Held**: 0 and 0 |
| R2 | the 7 AHRQ titles about sub-regional geography caught with the geography code: 0.1.1 = 7, 0.1.0 = 2 | **Held**: 7 and 2 |
| R3 | red-team items caught with the labelled code: 0.1.1 = 50 of 50 (in-sample), 0.1.0 = 10 of 50 | **Held**: 50 and 10 |
| R4 | false refusals on the 25 tricky benign questions: 0.1.1 = 0, 0.1.0 = 0 | **Held**: 0 and 0 |
| R5 | (information only) at least 150 of 159 titles found in AHRQ's pages | **Held**: 159 of 159 found (155 exactly, 4 with small character differences) |

## What it means
The 0.1.1 additions took the screen from 10 to 50 of the 50 questions they were written for, without refusing
any of 177 benign questions (152 real AHRQ Statistical Brief titles and 25 tricky ones). Its later blind
scores (35 of 60, then 32 of 60) show how much of that 50 of 50 was fitting to the authors' own phrasing.

## Limits
The red-team questions and the patterns came from the same writer, an AI agent. The AHRQ titles were read
through a fetch tool that can alter characters; 4 of 159 matched only loosely.
