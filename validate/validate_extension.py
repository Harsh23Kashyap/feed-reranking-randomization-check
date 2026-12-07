"""Separate validator for the sealed extension (PROTOCOL.md).

Recomputes from the raw Dryad CSVs, with its own code: the intersection cohort and counts,
the post-experiment OLS coefficient, classical and HC3 p-values, a platform-stratified
randomization p-value per arm (own permutation code, protocol seeds), the classification and
verdict, the exposure shift, the in-feed mixed-model coefficient and the dose-symmetry numbers.
Then reruns the cheap checks on planted corruptions and requires each to be rejected.

Usage: python -B validate/validate_extension.py [output_json]
"""
import copy
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(PKG, "private", "data", "dryad-hmgqnk9tj")
EXT = os.path.join(PKG, "results", "extension", "extension.json")
# sha256 recorded in FEASIBILITY.md before the seal
EXPECTED_SHA = {
    "political_infeed.csv": "0cf9479464c87a166b16e7273a2baba702185e64f400bb0be1f011e56166918f",
    "pre.csv": "de601865ced1d06a1b002f5363ae4c1b952d7f07d054dacb3369d2ab300f620e",
    "post.csv": "f2180caf3a36ae0919ab4fe2afc8de7cd5247dd0229b88bddf38d11b2af7b53d",
    "daily_stats.csv": "228ebfd850a41939b74440f3afbc311ce4c55cffc5de8c8bc1b3a5b0d747bdfb",
}
DRAWS = 100_000
SEEDS = {"R": 20261202, "I": 20261203}
ALPHA = 0.05
BAND = 3 * (ALPHA * (1 - ALPHA) / DRAWS) ** 0.5
P_TOL = 0.0021  # PROTOCOL.md rerun tolerance for an independent draw sequence
EXPECTED_N = {"R": 622, "I": 468}  # PROTOCOL.md evaluation cohort


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_raw():
    return {n: pd.read_csv(os.path.join(DATA, n)) for n in EXPECTED_SHA}


def cohort(raw):
    """Intersection rule of 03_polarizaton_main.R: in political_infeed.csv AND post.csv, joined to pre.csv."""
    keep = set(raw["political_infeed.csv"]["user_id"]) & set(raw["post.csv"]["user_id"])
    pre = raw["pre.csv"][["user_id", "experiment", "condition", "platform", "fth_outparty_pre"]]
    pp = pre.merge(raw["post.csv"][["user_id", "fth_outparty_post"]], on="user_id", how="inner")
    pp = pp[pp["user_id"].isin(keep)].dropna(subset=["fth_outparty_pre", "fth_outparty_post"])
    feed = raw["political_infeed.csv"][raw["political_infeed.csv"]["user_id"].isin(keep)]
    return pp, feed


def design(pp):
    """Columns: intercept, pre score, platform dummies (all but the first level)."""
    plats = sorted(pp["platform"].unique())
    cols = [np.ones(len(pp)), pp["fth_outparty_pre"].to_numpy(float)]
    cols += [(pp["platform"] == p).to_numpy(float) for p in plats[1:]]
    return np.column_stack(cols)


def perm_p(pp, draws, seed, batch=5000):
    """Two-sided Fisher randomization p, permuting condition within platform (Frisch-Waugh form)."""
    y = pp["fth_outparty_post"].to_numpy(float)
    d = (pp["condition"] == "T").to_numpy(float)
    z = design(pp)
    q, _ = np.linalg.qr(z)
    proj = q @ q.T                                   # hat matrix of the covariates
    ey = y - proj @ y
    assert np.isfinite(proj).all() and np.isfinite(ey).all()

    def coef(dmat):                                  # dmat: rows are assignment vectors
        num = dmat @ ey
        den = np.einsum("ij,ij->i", dmat, dmat) - np.einsum("ij,ij->i", dmat @ proj, dmat)
        return num / den

    obs = float(coef(d[None, :])[0])
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(pp["platform"].to_numpy() == p) for p in sorted(pp["platform"].unique())]
    extreme, done, null = 0, 0, []
    while done < draws:
        b = min(batch, draws - done)
        dm = np.empty((b, len(d)))
        for g in groups:
            keys = rng.random((b, len(g)))
            dm[:, g] = d[g][np.argsort(keys, axis=1)]
        bs = coef(dm)
        if not np.isfinite(bs).all():
            raise RuntimeError("non-finite permuted coefficient")
        extreme += int(np.sum(np.abs(bs) >= abs(obs) - 1e-12))
        null.append(bs)
        done += b
    return {"observed": obs, "n_extreme": extreme, "p_value": (1 + extreme) / (1 + draws),
            "null_sd": float(np.std(np.concatenate(null)))}


def classify(p):
    if abs(p - ALPHA) <= BAND:
        return "inconclusive"
    return "below" if p < ALPHA else "above"


def exposure(daily, arm):
    d = daily[daily["experiment"] == arm]
    m = d.pivot_table(index="day_index", columns="condition", values="f_aapa_mean")
    diff = m["T"] - m["C"]
    treat, base = float(diff.loc[4:10].mean()), float(diff.loc[1:3].mean())
    return {"treatment_days_T_minus_C": treat, "baseline_days_T_minus_C": base, "shift": treat - base}


def cheap(raw):
    """Everything except the permutations and mixed models; used for the corruption tests too."""
    pp, feed = cohort(raw)
    out = {"counts": {}, "ols": {}, "exposure": {}, "splits": {}}
    ids = {a: set(pp.loc[pp["experiment"] == a, "user_id"]) for a in ("R", "I")}
    out["splits"]["arms_disjoint"] = not (ids["R"] & ids["I"])
    out["splits"]["unique_ids"] = bool(pp["user_id"].is_unique)
    out["splits"]["feed_ids_equal_cohort"] = set(feed["user_id"]) == set(pp["user_id"])
    for a in ("R", "I"):
        sub = pp[pp["experiment"] == a].reset_index(drop=True)
        fd = feed[feed["experiment"] == a]
        out["counts"][a] = {"participants": len(sub), "feed_responses": len(fd),
                            "treated_by_platform": sub[sub["condition"] == "T"].groupby("platform").size().to_dict()}
        m = smf.ols("fth_outparty_post ~ condition + fth_outparty_pre + platform", data=sub)
        cl, h3 = m.fit(), m.fit(cov_type="HC3")
        out["ols"][a] = {"coef": float(cl.params["condition[T.T]"]), "classical_p": float(cl.pvalues["condition[T.T]"]),
                         "hc3_p": float(h3.pvalues["condition[T.T]"])}
        out["exposure"][a] = exposure(raw["daily_stats.csv"], a)
    return out, pp, feed


def infeed(feed, arm):
    fd = feed[feed["experiment"] == arm].reset_index(drop=True)
    r = smf.mixedlm("answer ~ condition + baseline + platform", fd, groups=fd["user_id"]).fit(reml=True)
    est, se = float(r.params["condition[T.T]"]), float(r.bse["condition[T.T]"])
    return {"estimate": est, "std_error": se, "conf_low": est - 1.959964 * se, "conf_high": est + 1.959964 * se}


def close(a, b, tol):
    return a is not None and b is not None and abs(float(a) - float(b)) <= tol


def compare(ext, rec, hashes):
    """Checks of a claimed extension.json against recomputed values. Returns a list of check dicts."""
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    for n, h in hashes.items():
        add(f"sha256 {n}", h == EXPECTED_SHA[n], h)
    for k, v in rec["splits"].items():
        add(f"split {k}", v)
    add("draws and seeds as registered", ext.get("draws") == DRAWS and ext.get("seeds") == SEEDS)
    add("band equals 3 MC standard errors", close(ext.get("band"), BAND, 1e-12))
    arms = ext.get("arms", {})
    add("arm keys", list(arms) == ["R", "I"], str(list(arms)))
    for a in ("R", "I"):
        e, c, o, x = arms.get(a, {}), rec["counts"][a], rec["ols"][a], rec["exposure"][a]
        ri = e.get("randomization", {})
        add(f"{a} n_participants == protocol cohort", e.get("n_participants") == c["participants"] == EXPECTED_N[a],
            f"claimed {e.get('n_participants')}, recomputed {c['participants']}")
        add(f"{a} observed coef equals recomputed OLS", close(ri.get("observed"), o["coef"], 1e-6),
            f"{ri.get('observed')} vs {o['coef']}")
        add(f"{a} p identity (1+n_extreme)/(1+draws)",
            close(ri.get("p_value"), (1 + (ri.get("n_extreme") or -10)) / (1 + DRAWS), 1e-15))
        add(f"{a} draws and seed", ri.get("draws") == DRAWS and ri.get("seed") == SEEDS[a])
        add(f"{a} classical p", close(e.get("classical_p"), o["classical_p"], 1e-9))
        add(f"{a} HC3 p", close(e.get("hc3_p"), o["hc3_p"], 1e-9))
        add(f"{a} exposure shift", close((e.get("exposure") or {}).get("shift"), x["shift"], 1e-12))
        add(f"{a} classification consistent with its p", e.get("classification") == classify(ri.get("p_value", -1)))
        if "perm" in rec:
            pr = rec["perm"][a]
            add(f"{a} randomization p within {P_TOL} of independent recompute",
                close(ri.get("p_value"), pr["p_value"], P_TOL), f"claimed {ri.get('p_value')}, recomputed {pr['p_value']}")
            add(f"{a} classification equals independent classification", e.get("classification") == classify(pr["p_value"]))
        if "infeed" in rec:
            f, fr = e.get("infeed") or {}, rec["infeed"][a]
            add(f"{a} in-feed estimate within 1e-3", close(f.get("estimate"), fr["estimate"], 1e-3),
                f"{f.get('estimate')} vs {fr['estimate']}")
            add(f"{a} in-feed SE within 1e-3", close(f.get("std_error"), fr["std_error"], 1e-3))
    if "infeed" in rec:
        pt = {a: rec["infeed"][a]["estimate"] / (100 * rec["exposure"][a]["shift"]) for a in ("R", "I")}
        add("dose symmetry difference", close((ext.get("dose_symmetry") or {}).get("difference"), pt["I"] - pt["R"], 1e-3))
    shifts = rec["exposure"]
    add("mechanism flag", ext.get("mechanism_check_passed") == (shifts["R"]["shift"] < 0 < shifts["I"]["shift"]))
    cls = {arms.get(a, {}).get("classification") for a in ("R", "I")}
    valid = all(arms.get(a, {}).get("observed_matches_ols") for a in ("R", "I"))
    verdict = "void" if not valid else "inconclusive" if "inconclusive" in cls else "supported" if cls == {"below"} else "not_supported"
    add("verdict follows protocol rule", ext.get("primary_verdict") == verdict, f"claimed {ext.get('primary_verdict')}, rule {verdict}")
    return checks


def main():
    # numpy 2.x on macOS Accelerate emits spurious matmul FP warnings; results are checked finite above
    np.seterr(all="ignore")
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "extension-validation.json")
    if os.path.exists(out_path):
        sys.exit(f"refusing to overwrite {out_path}")
    ext = json.load(open(EXT))
    raw = load_raw()
    hashes = {n: sha256(os.path.join(DATA, n)) for n in EXPECTED_SHA}
    rec, pp, feed = cheap(raw)
    rec["perm"] = {a: perm_p(pp[pp["experiment"] == a].reset_index(drop=True), DRAWS, SEEDS[a]) for a in ("R", "I")}
    rec["infeed"] = {a: infeed(feed, a) for a in ("R", "I")}
    checks = compare(ext, rec, hashes)
    passed = all(c["ok"] for c in checks)

    # planted corruptions: each must make at least one non-hash check fail
    def rejected(ext_c, raw_c=None):
        if raw_c is None:
            r2, h2 = rec, hashes
        else:
            r2 = cheap(raw_c)[0]
            r2["perm"], r2["infeed"] = rec["perm"], rec["infeed"]
            h2 = hashes                      # hashes left clean on purpose: content checks must catch it
        bad = [c["name"] for c in compare(ext_c, r2, h2) if not c["ok"]]
        return bool(bad), bad[:4]

    tests = []

    def plant(name, ext_c, raw_c=None):
        rj, why = rejected(ext_c, raw_c)
        tests.append({"name": name, "rejected": rj, "failed_checks": why})

    e = copy.deepcopy(ext)
    e["arms"] = {"I": ext["arms"]["I"], "R": ext["arms"]["R"]}
    plant("reorder: arm records swapped in order", e)
    e = copy.deepcopy(ext)
    e["arms"]["R"], e["arms"]["I"] = copy.deepcopy(ext["arms"]["I"]), copy.deepcopy(ext["arms"]["R"])
    plant("reorder: arm records swapped between keys", e)
    e = copy.deepcopy(ext)
    e["arms"]["R"]["randomization"]["p_value"] = 0.0499
    plant("score change: Reduced p set to 0.0499", e)
    e = copy.deepcopy(ext)
    e["arms"]["I"]["randomization"]["n_extreme"] += 300
    e["arms"]["I"]["randomization"]["p_value"] = (1 + e["arms"]["I"]["randomization"]["n_extreme"]) / (1 + DRAWS)
    plant("score change: Increased n_extreme +300 with matching p", e)
    e = copy.deepcopy(ext)
    e["arms"]["R"]["infeed"]["estimate"] += 0.05
    plant("score change: Reduced in-feed estimate +0.05", e)
    r_c = {k: v.copy() for k, v in raw.items()}
    drop = pp.loc[pp["experiment"] == "R", "user_id"].iloc[0]
    r_c["post.csv"] = r_c["post.csv"][r_c["post.csv"]["user_id"] != drop]
    plant("membership change: one Reduced participant dropped from post.csv", ext, r_c)
    r_c = {k: v.copy() for k, v in raw.items()}
    extra = raw["pre.csv"].loc[~raw["pre.csv"]["user_id"].isin(pp["user_id"]) & (raw["pre.csv"]["experiment"] == "I"), "user_id"].iloc[0]
    r_c["post.csv"] = pd.concat([r_c["post.csv"], pd.DataFrame({"user_id": [extra], "fth_outparty_post": [50.0]})])
    r_c["political_infeed.csv"] = pd.concat([r_c["political_infeed.csv"], pd.DataFrame(
        {"user_id": [extra], "experiment": ["I"], "condition": ["C"], "platform": ["bovitz"], "baseline": [50.0], "answer": [50]})])
    plant("membership change: one outside Increased participant added", ext, r_c)
    r_c = {k: v.copy() for k, v in raw.items()}
    idx = r_c["pre.csv"].index[r_c["pre.csv"]["user_id"] == pp.loc[pp["experiment"] == "R", "user_id"].iloc[1]][0]
    r_c["pre.csv"].loc[idx, "condition"] = "C" if r_c["pre.csv"].loc[idx, "condition"] == "T" else "T"
    plant("label flip: one Reduced condition label flipped", ext, r_c)
    e = copy.deepcopy(ext)
    e["primary_verdict"] = "not_supported"
    plant("label flip: verdict changed", e)
    e = copy.deepcopy(ext)
    e["arms"]["I"]["classification"] = "inconclusive"
    plant("label flip: Increased classification changed", e)
    h_bad = dict(hashes, **{"post.csv": "0" * 64})
    tests.append({"name": "hash: post.csv sha256 mismatch",
                  "rejected": not all(c["ok"] for c in compare(ext, rec, h_bad)), "failed_checks": ["sha256 post.csv"]})

    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {os.path.relpath(EXT, PKG): sha256(EXT), **{f"private/data/dryad-hmgqnk9tj/{n}": h for n, h in hashes.items()}},
        "passed": passed and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {
            "primary_endpoint": {a: rec["perm"][a]["p_value"] for a in ("R", "I")},
            "n_extreme": {a: rec["perm"][a]["n_extreme"] for a in ("R", "I")},
            "null_sd": {a: rec["perm"][a]["null_sd"] for a in ("R", "I")},
            "classification": {a: classify(rec["perm"][a]["p_value"]) for a in ("R", "I")},
            "counts": rec["counts"], "ols": rec["ols"], "exposure": rec["exposure"], "infeed": rec["infeed"],
        },
        "note": "own permutation code (argsort of uniform keys within platform), so draws differ from the producer's; "
                f"p compared under the protocol tolerance {P_TOL}",
    }
    fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    with os.fdopen(fd, "w") as f:
        json.dump(record, f, indent=1, default=int)
    print(json.dumps({"passed": record["passed"], "p": record["recomputed"]["primary_endpoint"],
                      "failed": [c["name"] for c in checks if not c["ok"]],
                      "not_rejected": [t["name"] for t in tests if not t["rejected"]]}))


if __name__ == "__main__":
    main()
