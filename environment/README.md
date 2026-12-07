# Environment setup on a fresh machine

1. Install uv (https://docs.astral.sh/uv/). Version used here: 0.11.31.
2. From this folder run `uv sync`. It installs CPython 3.12 and the exact versions in uv.lock into `.venv/`.
3. Download the 27 files of Dryad doi:10.5061/dryad.hmgqnk9tj (version 8, CC0) through a web browser into `private/data/dryad-hmgqnk9tj/` at the package root. Scripted downloads returned HTTP 401 or 403 here, so a browser is needed. Check each file against FEASIBILITY.md.
4. Run the tests: `.venv/bin/python -m pytest ../tests -q` from this folder.
5. Baseline refit: `.venv/bin/python ../scripts/run_baseline.py` (refuses to run if results/baseline/ exists).

No credentials, GPU or R install are needed.
