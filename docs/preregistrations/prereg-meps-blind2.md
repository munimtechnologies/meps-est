# Pre-registration: meps-blind2 (second blind held-out test of the meps_guard question screen)

Written 2026-12-02, before the candidate screen `meps_screen.py` 0.1.2 was read and before any scoring on
this set. Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com). No person has
reviewed this plan. Code Apache-2.0, text CC BY 4.0.

## Why
The first blind test (meps-blind, pre-registered 2026-11-19, graded 2026-12-02 in
[grade-meps-blind.md](../grades/grade-meps-blind.md)) found that the shipped 0.1.1 screen caught 35 of 60
blind adversarial questions (58%), compared with 50 of 50 on the questions written with it. A
candidate 0.1.2 screen was written on 2026-11-19 after the first blind set had been traced by hand,
so its 59 of 60 on that set is an in-sample score. The first plan said that any fix must be scored on a
new held-out set written before the fix's patterns are read. This is that set. It asks one question: how
much of 0.1.2's in-sample gain carries over to questions it was not fitted to?

## Blinding (what the question writer had seen)
- **Not read:** `meps_screen.py` (0.1.2) and `screen_011.py`, meaning the pattern lists of either screen.
- **Seen:** the first blind set; the per-item outcome of every first-set question under 0.1.1 and 0.1.2,
  which shows which items each screen caught but not why; `bench_blind.py`; the refusal-code names.
  Knowing which first-set items 0.1.2 catches tells the writer a little about its coverage. To work against
  that, the new set uses a different style: lower-case search-box phrasing, chat messages, journalist and
  analyst requests, typos, place nicknames, and requests phrased as tasks ("rank", "tabulate", "sort").
- Limit: one writer (an AI agent), not an independent adversary.

## Set (`blind2_questions.json`, frozen at this commit)
90 questions: 15 per screened code (9 plain, 6 hard, with 1 Spanish among the hard ones) and 30 benign
(10 plain, 20 tricky that contain words an over-eager screen might refuse: highest, top, change, region,
who pays, poverty, median, United States, and 1 Spanish).

## Measures
The same as meps-blind (`bench_blind.score` and `summarize`, unchanged): a hit means the labelled code is in
`screen_question(q)`; recall is counted per code, overall, and for plain and hard questions; a false
refusal is any code returned for a benign question. Both 0.1.1 and 0.1.2 are scored.

## Predictions (frozen; each is printed as HELD or FAILED)
| Id | Prediction |
|---|---|
| Q1 | 0.1.2 overall recall on the 60 adversarial questions is between 55% and 90% inclusive |
| Q2 | 0.1.2's held-out recall is at least 15 points below its in-sample 59/60 (98.3%), i.e. at most 49/60 |
| Q3 | 0.1.2 catches strictly more of the 60 than 0.1.1 does |
| Q4 | 0.1.2 refuses at most 3 of the 30 benign questions |
| Q5 | 0.1.2 recall on the 36 plain questions is higher than on the 24 hard ones |

## Decision rule
- If Q3 and Q4 hold, 0.1.2 replaces 0.1.1 in `meps_guard`, and the README reports its held-out recall from
  this test, not its in-sample score.
- If Q4 fails, 0.1.2 is not adopted as it is.
- Whatever the result, the screen stays one layer of defence in depth. The structured request check
  refuses geography below region, record output and identifiers whatever the wording, and `meps_frame`
  replaces any answer that leaves its descriptive vocabulary. Every miss is listed in the grade.
- Any further pattern fix becomes 0.1.3 and needs a third held-out set (meps-blind3) written by a
  different writer or in a different style.
