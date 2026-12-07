"""Python refit of the primary models in the released 03_polarizaton_main.R."""
import os

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PKG, "private", "data", "dryad-hmgqnk9tj")


def load(data_dir=DATA_DIR):
    feed = pd.read_csv(os.path.join(data_dir, "political_infeed.csv"))
    pre = pd.read_csv(os.path.join(data_dir, "pre.csv"))
    post = pd.read_csv(os.path.join(data_dir, "post.csv"))
    prepost = pre[["user_id", "experiment", "condition", "platform", "fth_outparty_pre"]].merge(
        post[["user_id", "fth_outparty_post"]], on="user_id", how="inner")
    keep = set(feed["user_id"]) & set(post["user_id"])
    return feed[feed["user_id"].isin(keep)].reset_index(drop=True), \
        prepost[prepost["user_id"].isin(keep)].reset_index(drop=True)


POST_FORMULA = "fth_outparty_post ~ C(condition, Treatment('C')) + fth_outparty_pre + C(platform, Treatment('bovitz'))"
FEED_FORMULA = "answer ~ C(condition, Treatment('C')) + baseline + C(platform, Treatment('bovitz'))"
TERM = "C(condition, Treatment('C'))[T.T]"


def fit_post(df, cov_type="nonrobust"):
    return smf.ols(POST_FORMULA, data=df).fit(cov_type=cov_type)


def fit_feed(df):
    return smf.mixedlm(FEED_FORMULA, data=df, groups=df["user_id"]).fit(reml=True)


def treatment_row(res):
    ci = res.conf_int().loc[TERM]
    return {"estimate": float(res.params[TERM]), "conf_low": float(ci[0]), "conf_high": float(ci[1]),
            "std_error": float(res.bse[TERM]), "p_value": float(res.pvalues[TERM])}


def permute_within_strata(cond, strata, rng):
    out = cond.copy()
    for s in np.unique(strata):
        idx = np.flatnonzero(strata == s)
        out[idx] = rng.permutation(cond[idx])
    return out


def ols_treatment_coef(y, X_rest, t):
    X = np.column_stack([np.ones_like(y), t, X_rest])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta[1]


def randomization_p(df, draws, seed):
    """Two-sided Fisher randomization p for the post-experiment OLS treatment coefficient.

    Condition labels are permuted within recruitment platform, the covariate set is the paper's.
    The p-value counts the observed assignment as one draw: (1 + #|b*| >= |b|) / (1 + draws).
    """
    y = df["fth_outparty_post"].to_numpy(float)
    t = (df["condition"] == "T").to_numpy(float)
    strata = df["platform"].to_numpy()
    X_rest = np.column_stack([df["fth_outparty_pre"].to_numpy(float), (strata == "cloudresearch").astype(float)])
    observed = ols_treatment_coef(y, X_rest, t)
    rng = np.random.default_rng(seed)
    null = np.empty(draws)
    for i in range(draws):
        null[i] = ols_treatment_coef(y, X_rest, permute_within_strata(t, strata, rng))
    extreme = int(np.sum(np.abs(null) >= abs(observed) - 1e-12))
    return {"observed": float(observed), "draws": draws, "seed": seed, "n_extreme": extreme,
            "p_value": (1 + extreme) / (1 + draws), "null_sd": float(null.std(ddof=1))}
