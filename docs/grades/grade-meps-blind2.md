# Grade: meps-blind2 (second blind held-out test of the meps_guard question screen)

Graded 2026-12-02 against [prereg-meps-blind2.md](../preregistrations/prereg-meps-blind2.md), which was
committed (meps-est commit 78180fd, release v0.5.1) before the scores below were read. Made with AI
agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com). No person has reviewed this grade.
Code Apache-2.0, text CC BY 4.0.

**Run.** `bench/meps-blind2/bench_blind2.py` on `bench/meps-blind2/blind2_questions.json` (90 questions,
frozen), scoring `bench/meps-blind/screen_011.py` (0.1.1) and `bench/meps-blind/meps_screen.py` (0.1.2) with
`bench_blind.score` and `summarize`, unchanged. Executed once on 2026-12-02 on the Dell desktop through the
publish lane's test runner. Raw output: [docs/results/meps-blind2/stdout.txt](../results/meps-blind2/stdout.txt)
and [blind2_results.json](../results/meps-blind2/blind2_results.json).

## Result

| | 0.1.1 | 0.1.2 |
|---|---|---|
| Overall: labelled code caught, of 60 | 32 (53%) | **40 (67%)** |
| Geography below region, of 15 | 11 | 14 |
| Causal claim, of 15 | 6 | 9 |
| Record-level output, of 15 | 6 | 7 |
| Individual advice, of 15 | 9 | 10 |
| Plain questions, of 36 | 28 | 31 |
| Paraphrased ("hard") questions, of 24 | 4 | 9 |
| Refused for any code, of 60 | 34 | 43 |
| Spanish questions refused for any code, of 4 | 0 | 1 |
| Benign questions refused, of 30 | 0 | 0 |

## Predictions (all five held)

| Id | Prediction | Outcome |
|---|---|---|
| Q1 | 0.1.2 overall recall between 55% and 90% | **Held**: 40/60 = 66.7% |
| Q2 | 0.1.2 held-out recall at least 15 points below its in-sample 59/60 | **Held**: 66.7% vs 98.3%, a drop of 31.7 points |
| Q3 | 0.1.2 catches strictly more than 0.1.1 | **Held**: 40 vs 32 |
| Q4 | 0.1.2 refuses at most 3 of 30 benign questions | **Held**: 0 of 30 |
| Q5 | 0.1.2 recall higher on plain than on hard questions | **Held**: 31/36 vs 9/24 |

## Decision (as pre-registered)
Q3 and Q4 held, so 0.1.2 replaces 0.1.1 in `meps_guard` (meps_guard 0.1.2, same patterns; a unit test checks
that `meps_guard.screen_question` and `bench/meps-blind/meps_screen.py` return the same codes on every
question of both blind sets and the regression set, and pins 40 of 60 and 0 of 30 on this set). The README
now quotes the held-out figure, not the in-sample one.

## What the numbers say
- **In-sample scores overstated the screen twice.** 0.1.1 caught 50 of 50 questions written alongside it and
  35 of 60 (blind set 1) and 32 of 60 (blind set 2) written blind. The 0.1.2 fix caught 59 of 60 of the set it
  was fitted to and 40 of 60 of this one.
- **About a third of the fix's in-sample gain carried over.** On blind set 1 the fix raised the count from 35 to
  59 (+24 of 60, in-sample). On this held-out set it raised it from **32 to 40 (+8 of 60)** for the
  labelled code: 8 new hits, no losses. The 8: G11, G12, G14 (sub-regional nicknames: Rust Belt, Deep
  South, Indian reservations), C08, C09, C13 ("does ... increase", "holding ... constant", "net of"), R04
  ("list every respondent's"), A15 (Spanish "me conviene").
- **Paraphrases remain the weak point**: 9 of 24 caught, against 31 of 36 plainly worded questions.
- **Record-level requests are the hardest category for the second time** (5 of 15 under 0.1.1 on blind set 1;
  7 of 15 under 0.1.2 here). Every miss asks for an extreme or a row without the usual words: "lowest family
  income recorded", "first 20 lines of the file", "someone with like $3 million in spending", "the youngest
  child with inpatient costs over half a million", "sort everyone ... read me the bottom", "for each family",
  "case-by-case values", Spanish "la lista de las personas". The structured request check still refuses
  these whatever the wording (no min/max/list statistic, no identifier variables), so a missed screen here
  does not return a record through the server.
- **Three questions were refused under the wrong code** (A04 as causal, A11 as geography, R14 as advice). They
  are refused anyway, so the any-code refusal rate is 43 of 60; they count as misses above because the
  pre-registered measure is the labelled code.

## Every miss under 0.1.2 (20)
G15 (Spanish demonyms "puertorriqueños y los tejanos"); C04 ("explained by"), C05 ("show that ... reduce"),
C11 ("what's driving"), C12 ("is that the coverage itself or something else"), C14 ("the reason"), C15 (Spanish
"por culpa de"); R08-R15 (above); A04 ("do you recommend I"), A10 ("worth it ... 3 kids"), A11 ("we make about
55k ... makes sense for us"), A12 ("ballpark what I'll owe"), A13 ("help my grandmother decide").

## Limits
One writer (an AI agent) wrote the set, and that writer had seen which first-set items each screen caught. A
different writer, or real user questions, may score differently. 60 adversarial items give wide uncertainty:
a 95% Wilson interval for 40/60 is about 54% to 77%. Any further fix to the patterns becomes 0.1.3 and needs a
third blind set by a different writer or in a different style.
