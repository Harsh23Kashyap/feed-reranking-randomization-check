# Exposure ledger

Which outcome data were looked at, by whom, and when, before the seal.

| Date | What was computed | Data touched | Outcome exposed |
|---|---|---|---|
| 2026-12-02 | Participant and response counts under the intersection rule (reading stage) | political_infeed.csv, pre.csv, post.csv | No outcome values, counts only |
| 2026-12-02 | Baseline refit of the 4 published models | Full evaluation cohort, both arms | Yes: treatment coefficients, model-based SEs and p-values, already published in the paper |
| 2026-12-02 | Discriminating-power check: 500-draw permutation null SD, classical and HC3 SE | Reduced arm post-experiment model, 622 participants | Null spread and SEs only; no randomization p-value computed for either arm |

Not computed before the seal: any randomization p-value (primary endpoint), the Increased arm permutation null, the HC3 p-values for the Increased arm, the in-feed randomization test.

The primary endpoint is therefore not blind in the strict sense: the observed coefficients and the Reduced arm null spread were known at registration. The ledger states this so a reader can weigh it.
