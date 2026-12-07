# Ideas

## Candidates

1. Randomization inference for the post-experiment effects. Permute condition within recruitment platform, keep the paper's OLS covariates, and compare the two-sided Fisher p-value with the published model-based p. Mechanism link: the causal claim rests on random assignment alone, so the test asks whether assignment by itself supports the 0.05 conclusion. Cost: seconds of CPU.
2. Dose-normalized symmetry across arms. Divide each arm's in-feed effect by its change in AAPA share (from daily_stats.csv) and test whether the two per-point effects are equal, as a linear exposure-response account predicts. Mechanism link: direct test of whether AAPA share is the active dose.
3. HC3 heteroskedasticity-robust standard errors for the post-experiment models. Cheap, but HC3 and classical SE differ by under 0.1% on the Reduced arm (results/dev/discrimination.json), so it cannot change any conclusion; kept as a secondary measure.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the reproduced paper itself (Piccardi et al., Science 2025, arXiv 2411.14652v2), whose SI covers moderators by baseline political share and the full population but, in the pages read, no randomization test and no per-dose comparison across arms.

## Chosen hypothesis

Candidate 1 is primary; candidate 2 is a secondary measure because the discriminating-power check shows it cannot be resolved at this cohort size (minimum detectable difference about 1.06 degrees per percentage point against an expected difference of 0.55; see PROTOCOL.md).

Hypothesis: the feed intervention moved AAPA exposure in opposite directions in the two arms (mechanism check on daily_stats.csv), and random assignment alone supports both post-experiment effects: the platform-stratified Fisher randomization p-value is below 0.05 in both arms.

Outcomes that can be told apart:
- Supported: both randomization p-values below 0.05 outside the Monte Carlo band.
- Not supported: at least one randomization p-value at or above 0.05 outside the band, meaning that arm's 0.05 conclusion depends on the model-based standard error.
- Inconclusive: a p-value inside the band 0.0479 to 0.0521.
