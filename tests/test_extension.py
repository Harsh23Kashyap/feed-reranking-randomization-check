import os
import sys

import numpy as np
import pandas as pd

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import rerank_models as rm  # noqa: E402
import run_extension as rx  # noqa: E402


def synthetic(n=400, effect=0.0, seed=0):
    rng = np.random.default_rng(seed)
    platform = rng.choice(["bovitz", "cloudresearch"], n)
    cond = rng.permutation(np.array(["T"] * (n // 2) + ["C"] * (n - n // 2)))
    pre = rng.uniform(0, 100, n)
    post = 0.8 * pre + effect * (cond == "T") - 1.0 * (platform == "cloudresearch") + rng.normal(0, 10, n)
    return pd.DataFrame({"condition": cond, "platform": platform, "fth_outparty_pre": pre, "fth_outparty_post": post})


def test_permutation_keeps_counts_per_stratum():
    df = synthetic()
    t = (df["condition"] == "T").to_numpy(float)
    s = df["platform"].to_numpy()
    p = rm.permute_within_strata(t, s, np.random.default_rng(1))
    for level in np.unique(s):
        assert p[s == level].sum() == t[s == level].sum()


def test_lstsq_coefficient_matches_statsmodels():
    df = synthetic(effect=3.0)
    t = (df["condition"] == "T").to_numpy(float)
    X = np.column_stack([df["fth_outparty_pre"], (df["platform"] == "cloudresearch").astype(float)])
    ours = rm.ols_treatment_coef(df["fth_outparty_post"].to_numpy(float), X, t)
    assert abs(ours - rm.fit_post(df).params[rm.TERM]) < 1e-9


def test_randomization_p_separates_null_and_effect():
    assert rm.randomization_p(synthetic(effect=0.0, seed=2), 999, 3)["p_value"] > 0.05
    assert rm.randomization_p(synthetic(effect=8.0, seed=2), 999, 3)["p_value"] < 0.01


def test_classify_band():
    assert rx.classify(0.05) == "inconclusive"
    assert rx.classify(0.03) == "below"
    assert rx.classify(0.07) == "at_or_above"


def test_preflight_refuses_without_seal(tmp_path):
    assert rx.preflight(str(tmp_path), str(tmp_path / "out"))[0].startswith("no seal")


def test_preflight_refuses_existing_output(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "freeze.json").write_text('{"files": {}}')
    (tmp_path / "out").mkdir()
    assert any("overwrite" in p for p in rx.preflight(str(tmp_path), str(tmp_path / "out")))


def test_exposure_shift_sign():
    rows = [{"experiment": "R", "condition": c, "day_index": d, "f_aapa_mean": v}
            for d in range(1, 11) for c, v in (("C", 0.10), ("T", 0.10 if d < 4 else 0.01))]
    out = rx.exposure_shift(pd.DataFrame(rows), "R")
    assert abs(out["shift"] + 0.09) < 1e-12
