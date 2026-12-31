# Randomization check of the feed-reranking polarization effects

[Study website](https://harsh23kashyap.github.io/feed-reranking-randomization-check/)

This project checks one result of Piccardi et al., "Reranking partisan animosity in algorithmic social media feeds alters affective polarization" (Science 2025, arXiv 2411.14652v2), using the authors' public data and R code (Dryad doi:10.5061/dryad.hmgqnk9tj, CC0).

## Question

The paper reports two post-experiment effects on out-party feeling (0 to 100 thermometer): +2.11 degrees when posts expressing antidemocratic attitudes and partisan animosity were pushed down (Reduced arm) and -2.48 degrees when they were pushed up (Increased arm), each with p near 0.035 from OLS. Do these stay below 0.05 when the p-value comes from the random assignment alone?

## Finding

Yes, in both arms (actual local execution, sealed protocol, one run). A Fisher randomization test that permutes condition within recruitment platform, with 100,000 draws per arm, gave:

| Arm | Participants | Randomization p | Draws at least as extreme | Classical OLS p (control) | HC3 p |
|---|---|---|---|---|---|
| Reduced | 622 | 0.0343 | 3,433 of 100,000 | 0.0349 | 0.0345 |
| Increased | 468 | 0.0351 | 3,508 of 100,000 | 0.0358 | 0.0385 |

The randomization and classical p-values are within 0.001 of each other, so the OLS error model does not drive these two conclusions. This agrees with the paper.

## What was reproduced, extended and measured

- Reproduced: a Python refit (statsmodels) of the post-experiment OLS and in-feed mixed models. 4 of 4 published coefficients and interval bounds (Tables S19 and S20) within 0.01; counts exact (622 and 468 participants, 6,116 and 4,778 in-feed responses). This is a refit, not a replay: the release has no fitted R outputs.
- Extended: the platform-stratified randomization test above, under a protocol sealed before the run (PROTOCOL.md, results/freeze.json).
- Checked: a separately written validator passed 37 of 37 checks and rejected 11 of 11 planted corruptions; a clean rerun matched 96 of 96 fields.

## The application

website/ is a static page that shows the question, the paper's result and ours with denominators. You can pick an arm, compare both arms, step through a 3-step playback, read the evidence list and export an evidence card. website/tools/check_export.py accepts an exported card only if every value matches the results.

## How to run

All commands run from this folder.

1. Environment: `cd environment && uv sync` (uv 0.11.31, CPython 3.12, versions pinned in environment/uv.lock).
2. Data: download the 27 Dryad files through a web browser into `private/data/dryad-hmgqnk9tj/` (scripted downloads returned 401 or 403). Check them against the sha256 values in FEASIBILITY.md.
3. Tests: `cd environment && .venv/bin/python -m pytest ../tests -q`
4. Validator on the saved outputs: `environment/.venv/bin/python validate/validate_extension.py "$(mktemp -d)/validation.json"`
5. Clean rerun: `environment/.venv/bin/python scripts/rerun_clean.py`
6. Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` to view it at 127.0.0.1.

## Evidence labels

- Actual local execution: the baseline refit, the extension run, the validator and the clean rerun.
- Separately implemented local validation: validate/validate_extension.py, which imports nothing from src/ or scripts/.

## Limits

- Only the 2 post-experiment coefficients on the paper's intersection population. Not the in-feed randomization test, the full population (Tables S21 and S22), the emotion outcomes or the post classifier.
- The sharp null tested is no effect for any participant. Rejecting it does not estimate the effect size more precisely than the paper does.
- Not run: an R cross-check with lme4 (R not installed), a search for later work reporting the same test, and a reading of the OSF preregistration.

## Licenses and credits

- Our code: MIT (LICENSE).
- Data and R code: Piccardi et al., Dryad doi:10.5061/dryad.hmgqnk9tj, CC0. See DATA_AND_LICENSES.md.
- Third-party credits: THIRD_PARTY_NOTICES.md.

## Assistance and affiliation

Written by Harsh Kashyap with help from AI coding tools; every number comes from the runs recorded in results/. This project is not affiliated with or endorsed by the paper's authors, Stanford University or any other institution.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
