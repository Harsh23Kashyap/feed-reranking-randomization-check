"""Baseline refit of Tables S19 and S20. Writes results/baseline/ once; refuses to overwrite."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
import rerank_models as rm  # noqa: E402

out_dir = os.path.join(PKG, "results", "baseline")
if os.path.exists(out_dir):
    sys.exit(f"refusing to overwrite {out_dir}")

started = time.time()
feed, prepost = rm.load()
rows = []
for arm in ("R", "I"):
    pp = prepost[prepost["experiment"] == arm]
    fd = feed[feed["experiment"] == arm]
    rows.append({"experiment": arm, "measure": "pre-post", "n_participants": int(pp["user_id"].nunique()),
                 "n_rows": len(pp), **rm.treatment_row(rm.fit_post(pp))})
    m = rm.fit_feed(fd)
    rows.append({"experiment": arm, "measure": "in-feed", "n_participants": int(fd["user_id"].nunique()),
                 "n_rows": len(fd), "converged": bool(m.converged), **rm.treatment_row(m)})

with integrity.open_new(os.path.join(out_dir, "polarization.json")) as f:
    json.dump({"rows": rows, "seconds": round(time.time() - started, 2),
               "inputs_sha256": {n: integrity.sha256_file(os.path.join(rm.DATA_DIR, n))
                                 for n in ("political_infeed.csv", "pre.csv", "post.csv")}}, f, indent=1)
for r in rows:
    print(json.dumps(r))
