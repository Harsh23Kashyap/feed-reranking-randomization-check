# Baseline fidelity: primary polarization models

Written 2026-12-02 before the baseline script ran. Verdict appended after the run.

## Reported

Source: Piccardi et al., Science 2025, arXiv 2411.14652v2, Figure 2 and SI Tables S19 (in-feed) and S20 (post-experiment). Treatment coefficients on the out-party feeling thermometer (0 to 100), intersection population:

| Arm | Measure | Coefficient | 95% CI | N |
|---|---|---|---|---|
| Reduced | post-experiment (OLS) | 2.11 | [0.15, 4.06] | 622 participants |
| Increased | post-experiment (OLS) | -2.48 | [-4.79, -0.17] | 468 participants |
| Reduced | in-feed (LMM) | 3.24 | [1.21, 5.27] | 6,116 responses |
| Increased | in-feed (LMM) | -2.56 | [-4.53, -0.59] | 4,778 responses |

Reported ordering: Reduced coefficient positive (warmer), Increased coefficient negative (colder), all four intervals exclude 0.

## Ours

- The authors release the analysis data and R code (Dryad doi:10.5061/dryad.hmgqnk9tj, CC0) but not the fitted model outputs (the R script writes `outputs/regressions/polarization.csv`, which is not in the release). So the baseline is a refit on the released data, compared with the published tables. No retraining exists in this paper; the models fit in seconds.
- Refit in Python: statsmodels 0.14.4 OLS for the post-experiment model and MixedLM (REML, random intercept per `user_id`) for the in-feed model, formulas copied from `03_polarizaton_main.R`. Reference is R lme4 with lmerTest; Wald intervals in broom.mixed use the normal quantile, and statsmodels MixedLM intervals do too.
- Optimizer differs (lme4 bobyqa versus statsmodels lbfgs), so the in-feed fits can differ in late digits.
- The baseline uses the full evaluation population of the paper because the reproduced quantity is the paper's own number; this exposes the outcome on that population (see results/exposure-ledger.md).

## Tolerance

Stated before running:

- Participant and response counts: exact match (622, 468, 6,116, 4,778).
- OLS coefficients and CI bounds: within 0.01 of the published two-decimal values (OLS is deterministic; only rounding should differ).
- MixedLM coefficients and CI bounds: within 0.02 of the published values.
- Sign ordering: Reduced positive, Increased negative, every 95% interval excludes 0.
- Any miss beyond these bounds is a discrepancy that is reported, not tuned away.

## Verdict

Within tolerance (actual local execution, 2026-12-02, 40.6 s, receipt results/baseline-receipt.json.gz, output results/baseline/polarization.json).

| Arm | Measure | Published | Refit | Max abs gap on coefficient or bound |
|---|---|---|---|---|
| Reduced | post-experiment | 2.11 [0.15, 4.06] | 2.109 [0.150, 4.068] | 0.008 (upper bound) |
| Increased | post-experiment | -2.48 [-4.79, -0.17] | -2.478 [-4.791, -0.165] | 0.005 |
| Reduced | in-feed | 3.24 [1.21, 5.27] | 3.240 [1.212, 5.268] | 0.002 |
| Increased | in-feed | -2.56 [-4.53, -0.59] | -2.558 [-4.529, -0.586] | 0.004 |

- Counts match exactly: 622 and 468 participants, 6,116 and 4,778 in-feed responses.
- Both MixedLM fits report converged.
- Ordering reproduced: Reduced positive, Increased negative, 4 of 4 intervals exclude 0.
- Model p-values from the refit: 0.0349 and 0.0358 post-experiment, 0.0017 and 0.0110 in-feed, matching the published 0.035, 0.036, 0.002 and 0.011.
- The Reduced post-experiment upper bound 4.068 would round to 4.07 against the published 4.06; the gap is 0.008, inside the 0.01 tolerance. Cause not checked.
