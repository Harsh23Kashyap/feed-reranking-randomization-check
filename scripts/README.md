# scripts

- run_baseline.py: refits the published models into results/baseline/ (refuses to run if that folder exists).
- dev_discrimination.py: the 500-draw development check used to set the number of draws.
- run_extension.py: the sealed randomization test; writes results/extension/.
- launch_extension.py: runs run_extension.py with the package venv and writes the receipt.
- rerun_clean.py: copies the sealed files into private/rerun/clean-1/, reruns the baseline and extension there and writes results/rerun.json.

Run each with environment/.venv/bin/python from the package folder.
