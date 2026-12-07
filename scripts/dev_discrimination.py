"""Pre-seal discriminating-power check: permutation null spread and timing on the Reduced arm only.

Records the null SD and runtime, not a randomization p-value, so the primary endpoint stays uncomputed.
"""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
import rerank_models as rm  # noqa: E402

DRAWS, SEED = 500, 20261201
_, prepost = rm.load()
df = prepost[prepost["experiment"] == "R"]
y = df["fth_outparty_post"].to_numpy(float)
t = (df["condition"] == "T").to_numpy(float)
strata = df["platform"].to_numpy()
X_rest = np.column_stack([df["fth_outparty_pre"].to_numpy(float), (strata == "cloudresearch").astype(float)])
rng = np.random.default_rng(SEED)
started = time.time()
null = np.array([rm.ols_treatment_coef(y, X_rest, rm.permute_within_strata(t, strata, rng)) for _ in range(DRAWS)])
seconds = time.time() - started
ols = rm.fit_post(df)
rec = {"slice": "Reduced arm, post-experiment model, 622 participants", "draws": DRAWS, "seed": SEED,
       "null_sd": float(null.std(ddof=1)), "classical_se": float(ols.bse[rm.TERM]),
       "hc3_se": float(rm.fit_post(df, "HC3").bse[rm.TERM]),
       "seconds_per_draw": seconds / DRAWS}
with integrity.open_new(os.path.join(PKG, "results", "dev", "discrimination.json")) as f:
    json.dump(rec, f, indent=1)
print(json.dumps(rec))
