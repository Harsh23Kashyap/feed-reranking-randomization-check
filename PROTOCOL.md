# Protocol: randomization inference for the reranking experiment's post-experiment effects

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal`, which hashes this file, the runner, the launcher, the model module, the tests and the lockfile into results/freeze.json. Before the seal the outcome data were exposed as listed in results/exposure-ledger.md: the baseline refit computed the published coefficients and model-based p-values on the full cohort, and a 500-draw permutation null spread was computed on the Reduced arm only. No randomization p-value was computed.

## Question

Piccardi et al. (Science 2025, arXiv 2411.14652v2) report post-experiment treatment effects of 2.11 (P = 0.035) and -2.48 (P = 0.036) degrees on the out-party feeling thermometer, using OLS with classical standard errors. Does random assignment alone, through a Fisher randomization test that permutes condition within recruitment platform, also put both effects below the 0.05 line?

## Hypothesis

Mechanism: the reranker changed each arm's share of AAPA posts in opposite directions, and condition was randomly assigned, so any post-experiment difference between treatment and control is caused by assignment. If the published conclusion holds without the OLS error model, the platform-stratified randomization p-value is below 0.05 in both arms.

- Supported: both randomization p-values below 0.05, each outside the Monte Carlo band.
- Not supported: at least one p-value at or above 0.05 outside the band; that arm's conclusion depends on the model-based standard error.
- Inconclusive: any p-value inside the band.

## Data

Dryad doi:10.5061/dryad.hmgqnk9tj, version 8, CC0: pre.csv, post.csv, political_infeed.csv and daily_stats.csv, sha256 in FEASIBILITY.md. De-identified; no new participants; no re-identification.

## Evaluation cohort

Fixed now: the paper's intersection population, the participants who appear in both political_infeed.csv and post.csv, split by experiment: 622 Reduced and 468 Increased. This is the smallest cohort that answers the question, because the question is about the published estimate on this population; a subset would test a different estimate and widen the null. Development slice used before the seal: the Reduced arm post-experiment data, for the permutation null spread and timing only (results/dev/discrimination.json).

## Methods

- For each arm, fit `fth_outparty_post ~ condition + fth_outparty_pre + platform` by least squares (same covariates as `03_polarizaton_main.R`).
- Draw 100,000 reassignments of condition, each a uniform permutation of the observed labels within each recruitment platform (keeps the treated count per platform), with seed 20261202 for Reduced and 20261203 for Increased (numpy default_rng).
- Refit the treatment coefficient on each draw. Two-sided p = (1 + number of draws with |b*| >= |b observed|) / (1 + 100,000).
- Validity check: the observed coefficient inside the permutation code must equal the statsmodels OLS coefficient within 1e-6; otherwise the run is void.
- Mechanism check: from daily_stats.csv, for each arm, (treatment minus control mean daily AAPA share over days 4 to 10) minus (the same over days 1 to 3). Passes if the shift is negative for Reduced and positive for Increased. The file indexes days 1 to 10 although its README says 0 to 9; days 1 to 3 are the 3 baseline days.
- Runner: scripts/run_extension.py, launched once through scripts/launch_extension.py inside `prt heavy`. It checks the seal and refuses to overwrite results/extension/.

## Control

The strongest equally informed comparison is the paper's own inference on the same model and data: the classical OLS p-value (0.0349 and 0.0358 in the refit) and the HC3 robust p-value. All three use the same cohort, outcome and covariates; only the source of the reference distribution differs.

## Primary endpoint

The two-sided platform-stratified randomization p-value for the post-experiment treatment coefficient, per arm. Numerical target: p < 0.05 in both arms. Expected from the development slice: Reduced null SD 1.037 against a classical SE of 0.998, so |b|/SD = 2.03 and a normal-approximation p near 0.042; the Increased arm was not looked at.

## Analysis plan

- Independent unit: the participant (one row per participant in the post-experiment model). No clustering beyond the platform strata used in the permutation.
- Precision floor: the Monte Carlo standard error of p at 0.05 with 100,000 draws is 0.00069; the inconclusive band is 0.05 plus or minus 3 standard errors, 0.0479 to 0.0521. The development-slice expectation for Reduced (about 0.042) is about 12 standard errors below 0.05. The 500-draw null SD itself carries about 3% sampling error, which puts the expected p anywhere from about 0.036 to 0.049, still outside the band; 100,000 draws were chosen over 20,000 because the 20,000-draw band (0.0454 to 0.0546) would cover part of that range.
- Minimum detectable effect: with a null SD of 1.037, a two-sided 0.05 test has 80% power for a true effect of 2.90 degrees in the Reduced arm. The observed 2.11 is below that, so a result above 0.05 is plausible and the test can go either way.
- Discordant-pair floor: not applicable (continuous outcome, no paired design).
- Equivalence margin for a tie: none on the effect size; a tie is defined only by the Monte Carlo band above.
- Method: Fisher randomization test, sharp null of no effect for any participant.
- Seeds: 20261202 (Reduced) and 20261203 (Increased).
- Inconclusive: any p-value in the band, or a void run.

## Secondary measures

- HC3 p-values for both arms.
- In-feed mixed-model coefficients refit inside the run (same as the baseline).
- Dose-normalized symmetry: in-feed coefficient divided by the AAPA share shift in percentage points, per arm, and the difference Increased minus Reduced with a normal 95% interval that treats the exposure shift as fixed. Pre-seal power check from published numbers: per-point SEs 0.115 (Reduced, 1.035 / 8.96) and 0.359 (Increased, 1.006 / 2.8), difference SE 0.377, minimum detectable difference at 80% power 1.06 degrees per point, against an expected difference near 0.55. This measure cannot resolve the question at this cohort size; it is reported as descriptive and makes no claim.

## Costs

About 0.93 ms per permutation draw on this laptop (500-draw timing), so about 93 s per arm for the permutations plus about 20 s per arm for the in-feed refit; under 5 minutes in total, CPU only, no network.

## Rerun tolerance

A clean rerun with the same seeds must reproduce each p-value exactly (same numpy version and lockfile). With different seeds, each p-value must agree within 0.0021 (3 Monte Carlo standard errors at 0.05) and the classification must not change unless a value falls in the band. The in-feed coefficients must match the baseline within 1e-3.

## Failure handling

- Seal broken or output directory present: the runner exits without writing.
- Validity check fails: the verdict is "void"; outputs are kept and a new run needs an AMENDMENT-1.md and a new run directory.
- A crash keeps the receipt, stdout and stderr in results/extension-receipt.json.gz; it is not rerun silently.
- Mechanism check fails: the primary result is still reported, with the note that the exposure manipulation is not visible in the released aggregates.

## Validation scope

A separate validator (different agent, not importing src/rerank_models.py or scripts/) recomputes the randomization p-values from raw CSVs with its own permutation code and the protocol's seeds rule, and checks the classification. Out of scope: the AAPA classifier, the in-feed randomization test, the full population (Tables S21, S22), and the emotion outcomes.

## Unrun

- The sealed extension: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/launch_extension.py`
- The validator in validate/ (not written yet).
- A cross-check of the refit in R with lme4 (R not installed).
- Novelty search of later work (quick depth).
