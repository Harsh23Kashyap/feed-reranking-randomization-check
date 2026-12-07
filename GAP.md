# Gap analysis

## Demonstrated

Piccardi et al. (Science 2025, arXiv 2411.14652v2) ran two parallel randomized field experiments on web X during July and August 2024 with partisan U.S. users. Reranking the "For you" feed to downrank posts that express antidemocratic attitudes and partisan animosity (AAPA) made participants warmer toward the other party; upranking them made participants colder. In the intersection population (622 Reduced, 468 Increased participants), the post-experiment OLS treatment coefficients are 2.11 [0.15, 4.06] and -2.48 [-4.79, -0.17] degrees on a 0 to 100 thermometer, and the in-feed mixed-model coefficients are 3.24 [1.21, 5.27] and -2.56 [-4.53, -0.59] (Tables S19, S20). Assumptions: OLS with classical standard errors for the post-experiment model, normal Wald intervals for the in-feed model, and a GPT-3.5 classifier that defines AAPA.

## Reproducible here

All four coefficients refit within 0.01 in Python from the CC0 release (BASELINE_FIDELITY.md, actual local execution). The release has per-participant pre, post and in-feed outcomes, condition, platform and baseline political share, plus per-day aggregate AAPA exposure by arm and condition (daily_stats.csv). It has no per-participant AAPA exposure during treatment and no post-level feed data, so per-person dose cannot be computed.

## Weakness

- The two post-experiment effects sit near the 0.05 line (P = 0.035 and 0.036). Their inference rests on the classical OLS standard error. A design-based test that uses only the randomization (permuting condition within recruitment platform) has not been reported in the 21 pages read.
- The two arms move AAPA exposure by very different amounts (Reduced: 10% to 1.04%; Increased: 10.6% to 13.4%, main text) yet give effects of similar size. A dose-linear account predicts a smaller Increased effect. The paper does not compare effect per point of exposure across arms in the pages read.

## Prior work

- The paper's own SI reports attrition tests, balance checks, heterogeneous effects by baseline political share and other moderators (`06_polarization_hte.R`), full-population models (Tables S21, S22), and preregistered LASSO covariate selection. Of the 15 released R scripts, a text search finds permutation or `randomizr` code in 2 (01_attrition.R and 02_balance.R, where it tests attrition and covariate balance) and in none of the outcome scripts. So the outcome models use model-based inference only in the release.
- No later work was searched (quick depth).

## Outcomes

- Useful: the randomization p-values for both post-experiment effects are computed with Monte Carlo error small enough to place each clearly above or below 0.05, either confirming the published inference or showing it depends on the model-based standard error.
- Tie: one or both p-values land inside the pre-stated Monte Carlo band around 0.05; reported as inconclusive.
- Failure: the runner cannot reproduce the observed coefficient inside the permutation code (mismatch with the baseline refit beyond 1e-6), which voids the run.
