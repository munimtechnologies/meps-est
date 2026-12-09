# Pre-registration: meps-medexp22, AHRQ's median expenditure (medEXP) and its standard error

Written 2026-12-09, before the run. Made with AI agents working in MV2's name (MV2, Munim, Inc.).
Apache-2.0. No person has checked this plan.

## Question

AHRQ's hc_use table publishes `medEXP`, the median expenditure per person with an expense, with a
standard error, for every pair of its demographic variables and by source of payment. meps-est does
not compute it (`meps_estimate` refuses `median` with UNSUPPORTED_STAT). AHRQ's `run_use.R` computes
it with `svyby(..., svyquantile, quantiles = 0.5, ci = TRUE, method = "constant")` on the design
restricted to people with TOTEXP > 0, and takes the fourth column of the result as the SE. Which
exact value rule and which standard-error rule reproduce AHRQ's published numbers, and does the rule
found on five cells reproduce the rest of the table?

## What is already known (development set, not graded)

Run 20261205T143504Z (`medexp_explore.json`, labelled exploratory) found that the inverse-CDF rule,
the smallest value whose weighted cumulative share reaches one half, gives exactly AHRQ's five
values for the national cell and the four Census regions (2,038; 2,196; 2,188; 1,914; 2,032).
Linear interpolation does not. No SE was computed. Those five cells are therefore the development
set: the SE rule is chosen on them, and they are excluded from every graded prediction below.

## Candidate standard-error rules (fixed before the run)

All follow Woodruff (1952) as the survey package does: a confidence interval for the proportion of
people at or below the estimated median, mapped back to dollars through the weighted CDF with the
same inverse-CDF rule, and SE = (upper - lower) / (2 z). The proportion's SE is the Taylor-series
domain SE of an indicator mean with VARSTR/VARPSU (meps_est.Design, the method that matched
24,505 hc_use cells). Twelve variants, in this fixed order of preference:

- indicator: `le` (x <= median) or `lt` (x < median);
- centre of the proportion interval: `phat` (the observed weighted share at the indicator) or
  `half` (exactly 0.5);
- z: `tgroup` (t at 0.975 with df = PSUs present in the cell minus strata present in the cell,
  survey's `degf` of a subset design), `tfull` (t with df = 364 - 105 = 259), `normal` (1.959964).

Order: for indicator in (le, lt), for centre in (phat, half), for z in (tgroup, tfull, normal).
If an interval endpoint falls outside (0, 1) the variant gives no SE for that cell.

## Procedure

1. Download the v0.6.0 modules (meps_est, meps_by, meps_tables, meps_use), read h243 with
   `meps_use.columns(2022)` and `meps_use.derive`, build the design.
2. Development set: compute the five cells under all 12 variants. The **chosen rule** is the first
   variant in the order above whose SE is within relative 1e-6 of AHRQ's on all five cells (values
   must also match within 1e-8). If none matches, there is no chosen rule and P2-P4 are not graded
   (P1 fails); every variant's numbers are still written out.
3. Held-out one-way cells: every `medEXP` row of DY2022.csv whose one side is `ind` and whose other
   side is one of agegrps, married, race, sex, poverty, health, mnhlth, education, employed,
   insurance (the "All persons" level, which is the national cell, excluded). The cell is people in
   that level with TOTEXP22 > 0; the value is the median of TOTEXP22.
4. Source of payment: the six `medEXP` rows `sop` x `ind` (Any source, Out of pocket, Private,
   Medicare, Medicaid, Other): people with a positive amount from that source; median of that
   amount. "Any source" repeats the national number by construction and is reported but excluded
   from P3.
5. Two-way cells: for every pair of the ten variables in step 3 plus region (55 pairs, fixed order:
   pairs (a, b) with a before b in the list agegrps, region, married, race, sex, poverty, health,
   mnhlth, education, employed, insurance), every level pair with a published value, in that order,
   until 420 s of total run time have elapsed. The number planned and the number computed are
   recorded.
6. Rows whose published value or SE is blank (suppressed) are counted and skipped.

## Predictions (graded exactly as written)

- **P1 (primary):** at least one of the 12 variants matches AHRQ's SE within relative 1e-6 on all
  five development cells.
- **P2:** with the chosen rule, every held-out one-way cell with a published value matches in value
  within 1e-8, and at least 99% match in SE within relative 1e-6.
- **P3:** with the chosen rule, the five sop cells other than "Any source" match in value within
  1e-8 and in SE within relative 1e-6.
- **P4:** with the chosen rule, among the two-way cells computed inside the time budget (graded
  only if at least 100 were computed), every value matches within 1e-8 and at least 99% of SEs
  match within relative 1e-6.

## What a failure would mean

- P1 failing: AHRQ's SE comes from a rule outside the twelve (for example a different interval
  type, a different df, or a different mapping of the interval back to dollars); the result is
  a negative and the written-out numbers say how far off each variant is.
- P2-P4 failing while P1 holds: the rule found on five cells does not generalise; medEXP stays
  unsupported until a rule does.
- Passing: meps_use 0.2.0 gets `medEXP` with that rule, `meps_estimate` gets `median`, and the
  refusal UNSUPPORTED_STAT no longer applies to it.
