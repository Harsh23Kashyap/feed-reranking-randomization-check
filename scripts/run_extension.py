"""Sealed extension run: randomization inference for the post-experiment effects (PROTOCOL.md).

Refuses to start if the seal is broken or results/extension/ already exists.
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402
import rerank_models as rm  # noqa: E402

DRAWS = 100_000
SEEDS = {"R": 20261202, "I": 20261203}
ALPHA = 0.05
BAND = 3 * (ALPHA * (1 - ALPHA) / DRAWS) ** 0.5
BASELINE_DAYS, TREATMENT_DAYS = range(1, 4), range(4, 11)


def preflight(pkg, out_dir):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        return ["no seal: results/freeze.json missing"]
    problems = integrity.check_seal(pkg)
    if os.path.exists(out_dir):
        problems.append(f"refusing to overwrite {out_dir}")
    return problems


def classify(p):
    if abs(p - ALPHA) <= BAND:
        return "inconclusive"
    return "below" if p < ALPHA else "at_or_above"


def exposure_shift(daily, arm):
    d = daily[daily["experiment"] == arm]
    def mean(cond, days):
        return float(d[(d["condition"] == cond) & d["day_index"].isin(days)]["f_aapa_mean"].mean())
    treat = mean("T", TREATMENT_DAYS) - mean("C", TREATMENT_DAYS)
    base = mean("T", BASELINE_DAYS) - mean("C", BASELINE_DAYS)
    return {"treatment_days_T_minus_C": treat, "baseline_days_T_minus_C": base, "shift": treat - base}


def main():
    out_dir = os.path.join(PKG, "results", "extension")
    problems = preflight(PKG, out_dir)
    if problems:
        sys.exit("preflight failed: " + "; ".join(problems))
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    feed, prepost = rm.load()
    daily = pd.read_csv(os.path.join(rm.DATA_DIR, "daily_stats.csv"))
    out = {"draws": DRAWS, "seeds": SEEDS, "band": BAND, "arms": {}}

    for arm in ("R", "I"):
        started = time.time()
        pp = prepost[prepost["experiment"] == arm].reset_index(drop=True)
        ols = rm.fit_post(pp)
        hc3 = rm.fit_post(pp, "HC3")
        ri = rm.randomization_p(pp, DRAWS, SEEDS[arm])
        coef_gap = abs(ri["observed"] - float(ols.params[rm.TERM]))
        fd = feed[feed["experiment"] == arm]
        feed_row = rm.treatment_row(rm.fit_feed(fd))
        out["arms"][arm] = {
            "n_participants": len(pp), "randomization": ri, "classification": classify(ri["p_value"]),
            "observed_matches_ols": coef_gap < 1e-6, "coef_gap": coef_gap,
            "classical_p": float(ols.pvalues[rm.TERM]), "hc3_p": float(hc3.pvalues[rm.TERM]),
            "exposure": exposure_shift(daily, arm), "infeed": feed_row,
            "seconds": round(time.time() - started, 2)}
        integrity.append_progress(progress, {"arm": arm, "done": True, "seconds": out["arms"][arm]["seconds"]})

    r, i = out["arms"]["R"], out["arms"]["I"]
    per_point = {a: {"estimate": out["arms"][a]["infeed"]["estimate"] / (100 * out["arms"][a]["exposure"]["shift"]),
                     "std_error": out["arms"][a]["infeed"]["std_error"] / abs(100 * out["arms"][a]["exposure"]["shift"])}
                 for a in ("R", "I")}
    diff = per_point["I"]["estimate"] - per_point["R"]["estimate"]
    se = (per_point["I"]["std_error"] ** 2 + per_point["R"]["std_error"] ** 2) ** 0.5
    out["dose_symmetry"] = {"per_point": per_point, "difference": diff, "std_error": se,
                            "ci95": [diff - 1.96 * se, diff + 1.96 * se],
                            "note": "exposure shift treated as fixed; descriptive only, underpowered by design"}
    mech = (r["exposure"]["shift"] < 0) and (i["exposure"]["shift"] > 0)
    out["mechanism_check_passed"] = bool(mech)
    valid = r["observed_matches_ols"] and i["observed_matches_ols"]
    classes = {r["classification"], i["classification"]}
    if not valid:
        verdict = "void"
    elif "inconclusive" in classes:
        verdict = "inconclusive"
    elif classes == {"below"}:
        verdict = "supported"
    else:
        verdict = "not_supported"
    out["primary_verdict"] = verdict
    with integrity.open_new(os.path.join(out_dir, "extension.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"primary_verdict": verdict, "R_p": r["randomization"]["p_value"],
                      "I_p": i["randomization"]["p_value"], "mechanism": mech}))


if __name__ == "__main__":
    main()
