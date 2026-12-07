# Findings: randomization inference for the post-experiment effects in Piccardi et al. (Science 2025)

Paper: Piccardi et al., "Reranking partisan animosity in algorithmic social media feeds alters affective polarization", Science 2025, arXiv 2411.14652v2. Data and R code: Dryad doi:10.5061/dryad.hmgqnk9tj, CC0.

## Primary result

The two post-experiment effects stay below 0.05 when the p-value comes from random assignment alone, with no OLS error model. The test is a Fisher randomization test that permutes condition within recruitment platform, with 100,000 draws per arm (actual local execution, sealed protocol, one run).

- Reduced arm (n = 622 participants): randomization p = 0.0343, from 3,433 of 100,000 draws at least as extreme as the observed coefficient of 2.11 degrees.
- Increased arm (n = 468 participants): randomization p = 0.0351, from 3,508 of 100,000 draws at least as extreme as the observed coefficient of -2.48 degrees.

Both values fall outside the inconclusive band of 0.0479 to 0.0521 (0.05 plus or minus 3 Monte Carlo standard errors). Under the rule fixed before the run, the verdict is "supported". This agrees with the paper.

## Control

The control is the paper's own inference, refit on the same model, cohort and covariates:

| Arm | Randomization p | Classical OLS p | HC3 p |
|---|---|---|---|
| Reduced (622) | 0.0343 | 0.0349 | 0.0345 |
| Increased (468) | 0.0351 | 0.0358 | 0.0385 |

The randomization and classical p-values are within 0.001 of each other in both arms. For these two coefficients the OLS standard error does not drive the conclusion.

## Checks

- Validity: inside the permutation code, the observed coefficient equals the statsmodels OLS coefficient, with gaps of 4.4e-16 (Reduced) and 2.7e-14 (Increased).
- Mechanism: from the released daily aggregates, the treatment-minus-control share of AAPA posts moved by -0.0963 in Reduced and +0.0377 in Increased (days 4 to 10 against days 1 to 3). The signs match the manipulation.
- Separate validation (separately implemented local validation): a validator with its own permutation code passed 37 of 37 checks and rejected 11 of 11 planted corruptions. Its recomputed p-values were 0.0346 (3,464 of 100,000) and 0.0353 (3,527 of 100,000), within the protocol tolerance of 0.0021 of the producer's values.
- Clean rerun: 96 of 96 compared fields matched the first run exactly (timings excluded).
- Baseline refit: 4 of 4 published coefficients and interval bounds (Tables S19 and S20) were within 0.01. The counts matched exactly: 622 and 468 participants, 6,116 and 4,778 in-feed responses.

## Secondary measures

- In-feed mixed-model coefficients refit inside the run: 3.240 [1.212, 5.268] (Reduced) and -2.558 [-4.529, -0.586] (Increased), equal to the baseline to 3 decimals.
- Dose-normalized symmetry, Increased minus Reduced: -0.342 degrees per percentage point, 95% interval [-0.906, 0.222]. The registered minimum detectable difference was 1.06 degrees per point, so this measure cannot settle whether the two arms respond symmetrically. It is descriptive only.

## What failed

- The run had no failures. The development estimate of the Reduced null spread (SD 1.037 on 500 draws) came out about 4% high: the SD was 0.997 on 100,000 draws.
- The Dryad files could not be fetched with curl (401 or 403). They came through a browser session, so a fresh machine needs the same manual step.

## Limits

- The test covers the 2 post-experiment coefficients on the paper's intersection population only. It does not cover the in-feed randomization test, the full population (Tables S21 and S22), the emotion outcomes or the AAPA classifier.
- The refit is in Python (statsmodels). The fitted outputs from the original R code are not in the Dryad release, so this is a refit and not a replay of the authors' numbers.
- The sharp null tested here is no effect for any participant. A small p-value rejects that null. It does not estimate the effect size more precisely than the paper does.
- Before the seal, the outcome data were exposed through the baseline refit and a 500-draw null spread on the Reduced arm (results/exposure-ledger.md). No randomization p-value was computed before the seal.

## Unrun

- Cross-check of the refit in R with lme4 and lmerTest (R not installed): `Rscript private/data/dryad-hmgqnk9tj/03_polarizaton_main.R`
- Novelty search of later work that may already report a randomization test on these data (quick depth).
- The OSF preregistration was not read.
