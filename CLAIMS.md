# Claims

Every sentence and number that can appear on the site or in the email. Evidence pointers are JSON pointers into the named files.

## C1 (actual local execution)

Reduced arm (n = 622 participants): randomization p = 0.0343, from 3,433 of 100,000 draws at least as extreme as the observed coefficient of 2.11 degrees.

Evidence: results/extension/extension.json#/arms/R/randomization/p_value, results/extension/extension.json#/arms/R/randomization/n_extreme, results/extension/extension.json#/arms/R/n_participants, results/extension/extension.json#/arms/R/randomization/observed

Display values: 622, 0.0343, 3,433, 100,000, 2.11

## C2 (actual local execution)

Increased arm (n = 468 participants): randomization p = 0.0351, from 3,508 of 100,000 draws at least as extreme as the observed coefficient of -2.48 degrees.

Evidence: results/extension/extension.json#/arms/I/randomization/p_value, results/extension/extension.json#/arms/I/randomization/n_extreme, results/extension/extension.json#/arms/I/n_participants, results/extension/extension.json#/arms/I/randomization/observed

Display values: 468, 0.0351, 3,508, 100,000, -2.48

## C3 (actual local execution)

Both values fall outside the inconclusive band of 0.0479 to 0.0521 (0.05 plus or minus 3 Monte Carlo standard errors); under the rule fixed before the run, the verdict is "supported".

Evidence: results/extension/extension.json#/band, results/extension/extension.json#/primary_verdict, PROTOCOL.md

Display values: 0.0479, 0.0521, 0.05, 3

## C4 (actual local execution)

Control: classical OLS p is 0.0349 (Reduced) and 0.0358 (Increased); HC3 p is 0.0345 and 0.0385.

Evidence: results/extension/extension.json#/arms/R/classical_p, results/extension/extension.json#/arms/I/classical_p, results/extension/extension.json#/arms/R/hc3_p, results/extension/extension.json#/arms/I/hc3_p

Display values: 0.0349, 0.0358, 0.0345, 0.0385

## C5 (actual local execution)

The randomization and classical p-values are within 0.001 of each other in both arms.

Evidence: results/extension/extension.json#/arms/R/classical_p, results/extension/extension.json#/arms/I/classical_p

Display values: 0.001

## C6 (actual local execution)

Inside the permutation code, the observed coefficient equals the statsmodels OLS coefficient, with gaps of 4.4e-16 (Reduced) and 2.7e-14 (Increased).

Evidence: results/extension/extension.json#/arms/R/coef_gap, results/extension/extension.json#/arms/I/coef_gap

Display values: 4.4e-16, 2.7e-14

## C7 (actual local execution)

The treatment-minus-control share of AAPA posts moved by -0.0963 in Reduced and +0.0377 in Increased (days 4 to 10 against days 1 to 3).

Evidence: results/extension/extension.json#/arms/R/exposure/shift, results/extension/extension.json#/arms/I/exposure/shift

Display values: -0.0963, +0.0377, 4, 10, 1, 3

## C8 (separately implemented local validation)

A validator with its own permutation code passed 37 of 37 checks and rejected 11 of 11 planted corruptions; its recomputed p-values were 0.0346 (3,464 of 100,000) and 0.0353 (3,527 of 100,000), within the protocol tolerance of 0.0021.

Evidence: results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests, results/extension-validation.json#/recomputed/primary_endpoint, results/extension-validation.json#/recomputed/n_extreme

Display values: 37, 11, 0.0346, 3,464, 100,000, 0.0353, 3,527, 0.0021

## C9 (clean rerun)

Clean rerun: 96 of 96 compared fields matched the first run exactly (timings excluded).

Evidence: results/rerun.json#/compared, results/rerun.json#/matched, results/rerun.json#/differences

Display values: 96

## C10 (actual local execution)

Baseline refit: 4 of 4 published coefficients and interval bounds (Tables S19 and S20) were within 0.01; counts matched exactly: 622 and 468 participants, 6,116 and 4,778 in-feed responses.

Evidence: results/baseline/polarization.json#/rows, BASELINE_FIDELITY.md

Display values: 4, 0.01, S19, S20, 622, 468, 6,116, 4,778

## C11 (actual local execution)

In-feed mixed-model coefficients refit inside the run: 3.240 [1.212, 5.268] (Reduced) and -2.558 [-4.529, -0.586] (Increased), equal to the baseline to 3 decimals.

Evidence: results/extension/extension.json#/arms/R/infeed, results/extension/extension.json#/arms/I/infeed, results/rerun.json#/infeed_vs_baseline_gap

Display values: 3.240, 1.212, 5.268, -2.558, -4.529, -0.586, 3

## C12 (actual local execution)

Dose-normalized symmetry, Increased minus Reduced: -0.342 degrees per percentage point, 95% interval [-0.906, 0.222]; the registered minimum detectable difference was 1.06, so this is descriptive only.

Evidence: results/extension/extension.json#/dose_symmetry/difference, results/extension/extension.json#/dose_symmetry/ci95, PROTOCOL.md

Display values: -0.342, 95, -0.906, 0.222, 1.06

## C13 (actual local execution)

The development estimate of the Reduced null spread (SD 1.037 on 500 draws) came out about 4% high: the SD was 0.997 on 100,000 draws.

Evidence: results/dev/discrimination.json, results/extension/extension.json#/arms/R/randomization/null_sd

Display values: 1.037, 500, 4%, 0.997, 100,000

## C14 (unrun)

Cross-check of the refit in R with lme4 and lmerTest is not run (R not installed).

Evidence: PROTOCOL.md

Display values: none
