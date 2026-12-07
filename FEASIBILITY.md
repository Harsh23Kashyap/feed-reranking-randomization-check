# Feasibility

Checked 2026-12-02 on the local Apple laptop (CPU only).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- Python packages pinned in environment/pyproject.toml and locked in environment/uv.lock: numpy 2.2.6, pandas 2.2.3, scipy 1.15.3, statsmodels 0.14.4, pytest 8.4.2.
- R is not installed and is not needed; the released R scripts are the reference only.

## Install commands used

```
cd environment
uv lock
uv sync
```

## Pinned inputs

Dryad doi:10.5061/dryad.hmgqnk9tj, version 8, CC0. All 27 files in private/data/dryad-hmgqnk9tj/ matched Dryad's sha256 at download (reading stage). The files the runners read, with sha256:

| File | sha256 |
|---|---|
| political_infeed.csv | 0cf9479464c87a166b16e7273a2baba702185e64f400bb0be1f011e56166918f |
| pre.csv | de601865ced1d06a1b002f5363ae4c1b952d7f07d054dacb3369d2ab300f620e |
| post.csv | f2180caf3a36ae0919ab4fe2afc8de7cd5247dd0229b88bddf38d11b2af7b53d |
| daily_stats.csv | 228ebfd850a41939b74440f3afbc311ce4c55cffc5de8c8bc1b3a5b0d747bdfb |

## Preflight

- Baseline refit of the 4 published models: 40.6 s, exit 0, within tolerance (BASELINE_FIDELITY.md).
- Permutation timing on the Reduced arm: 0.93 ms per draw (500 draws). The sealed primary run of 100,000 draws per arm is about 93 s per arm, about 3 to 4 minutes total, so it goes through `prt heavy`.
- Released data quirk: daily_stats.csv indexes days 1 to 10, while its README says 0 to 9. The protocol treats days 1 to 3 as baseline and 4 to 10 as intervention, matching "3 baseline days, 7 treatment days" in the paper.

## Fit

Every step fits the CPU budget. No network access is needed after the one-time browser download of the Dryad files.
