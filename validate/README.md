# validate

validate_extension.py: a separate validator that imports nothing from src/ or scripts/. It reads the 4 Dryad CSVs and results/extension/extension.json, recomputes the cohort, coefficients and randomization p-values with its own permutation code, and rejects planted corruptions. Usage: `environment/.venv/bin/python validate/validate_extension.py <output.json>` (default output results/extension-validation.json).
