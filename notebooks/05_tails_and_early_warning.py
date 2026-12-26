# %%
"""Tail response and early warning from the Baa spread.

Part 1: quantile regression of 12-month spread changes on 12-month unemployment changes.
        The mean (OLS) response answers the question for average conditions. The upper
        quantiles show how much spreads widen in the bad tail, which the severe scenario needs.
        Standard errors use a moving-block bootstrap (block length 12) because 12-month
        changes overlap and are serially correlated.

Part 2: probit of a recession starting within the next 12 months on the current Baa spread
        and, from 1976, the 10-year minus 2-year slope. The out-of-sample test trains on
        data before 1990 and tests from 1990, which includes the 2001, 2007 and 2020 recessions.

Run from the project root: python notebooks/05_tails_and_early_warning.py
Requires data/processed/monthly_panel.csv.
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "monthly_panel.csv"
TABLES = ROOT / "reports" / "tables"
TABLES.mkdir(parents=True, exist_ok=True)

HORIZON = 12
QUANTILES = [0.05, 0.25, 0.50, 0.90, 0.95]
UNRATE_SHOCK = 2.0
BOOT_REPS = 300
BLOCK = 12
SPLIT = pd.Timestamp("1990-01-01")
RNG = np.random.default_rng(42)

RECESSIONS = [
    ("1973-11-30", "1975-03-31"),
    ("1980-01-31", "1980-07-31"),
    ("1981-07-31", "1982-11-30"),
    ("1990-07-31", "1991-03-31"),
    ("2001-03-31", "2001-11-30"),
    ("2007-12-31", "2009-06-30"),
    ("2020-02-29", "2020-04-30"),
]

panel = pd.read_csv(PANEL, index_col="month_end", parse_dates=True)

# %% [markdown]
# ## Part 1: tail response to a 12-month rise in unemployment

# %%
tail = pd.DataFrame({
    "dy": panel["spread_baa"] - panel["spread_baa"].shift(HORIZON),
    "du": panel["UNRATE"] - panel["UNRATE"].shift(HORIZON),
}).dropna()


def quantile_slope(x: np.ndarray, y: np.ndarray, q: float) -> float:
    res = sm.QuantReg(y, sm.add_constant(x)).fit(q=q, max_iter=5000)
    return float(res.params[1])


def block_indices(n: int) -> np.ndarray:
    n_blocks = int(np.ceil(n / BLOCK))
    starts = RNG.integers(0, n - BLOCK + 1, n_blocks)
    return np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]


x_all = tail["du"].to_numpy()
y_all = tail["dy"].to_numpy()
n_obs = len(tail)

ols = sm.OLS(y_all, sm.add_constant(x_all)).fit()
print(f"Sample: {tail.index[0].date()} to {tail.index[-1].date()}, n = {n_obs}")
print(f"OLS mean response per point of unemployment (12 months): {ols.params[1]:.3f} pp")

rows = []
for q in QUANTILES:
    point = quantile_slope(x_all, y_all, q)
    boot = np.empty(BOOT_REPS)
    for r in range(BOOT_REPS):
        idx = block_indices(n_obs)
        boot[r] = quantile_slope(x_all[idx], y_all[idx], q)
    lo, hi = np.percentile(boot, [5, 95])
    rows.append({
        "quantile": q,
        "slope_pp_per_point": point,
        "boot_se": float(boot.std(ddof=1)),
        "ci90_low": float(lo),
        "ci90_high": float(hi),
        "two_point_shock_pp": point * UNRATE_SHOCK,
    })

tail_table = pd.DataFrame(rows)
print("\nQuantile regression of 12-month spread change on 12-month unemployment change")
print(tail_table.round(3).to_string(index=False))

# %% [markdown]
# ## Part 2: recession early warning

# %%
recession = pd.Series(0.0, index=panel.index)
for start, end in RECESSIONS:
    recession.loc[pd.Timestamp(start):pd.Timestamp(end)] = 1.0

# Label: a recession month occurs in any of the next HORIZON months
future = pd.concat([recession.shift(-k) for k in range(1, HORIZON + 1)], axis=1)
complete = future.notna().all(axis=1)
label = future.max(axis=1).where(complete)

m1 = pd.DataFrame({"y": label, "spread": panel["spread_baa"]}).dropna()
m2 = pd.DataFrame({"y": label, "spread": panel["spread_baa"], "slope": panel["slope_10y_2y"]}).dropna()


def auc(scores: np.ndarray, labels: np.ndarray) -> float:
    ranks = pd.Series(scores).rank().to_numpy()
    pos = labels == 1
    n_pos, n_neg = pos.sum(), (~pos).sum()
    return float((ranks[pos].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))


def fit_probit(df: pd.DataFrame, cols: list):
    # Newey-West standard errors: the 12-month forward labels overlap, so adjacent months are correlated
    X = sm.add_constant(df[cols])
    return sm.Probit(df["y"], X).fit(disp=0, cov_type="HAC", cov_kwds={"maxlags": HORIZON})


probit_rows = []
auc_rows = []
for label_name, data, cols in [
    ("Spread only, 1953 onward", m1, ["spread"]),
    ("Spread and slope, 1976 onward", m2, ["spread", "slope"]),
]:
    full = fit_probit(data, cols)
    for c in cols:
        probit_rows.append({
            "model": label_name,
            "variable": c,
            "coef": full.params[c],
            "z": full.tvalues[c],
            "p_value": full.pvalues[c],
        })
    train = data[data.index < SPLIT]
    test = data[data.index >= SPLIT]
    oos_model = fit_probit(train, cols)
    test_scores = oos_model.predict(sm.add_constant(test[cols], has_constant="add"))
    auc_rows.append({
        "model": label_name,
        "in_sample_auc": auc(full.predict(sm.add_constant(data[cols])).to_numpy(), data["y"].to_numpy()),
        "train_n": len(train),
        "test_n": len(test),
        "test_auc": auc(test_scores.to_numpy(), test["y"].to_numpy()),
        "test_base_rate": float(test["y"].mean()),
        "pseudo_r2": float(full.prsquared),
    })

probit_table = pd.DataFrame(probit_rows)
auc_table = pd.DataFrame(auc_rows)
print("\nProbit: recession starting within 12 months")
print(probit_table.round(4).to_string(index=False))
print("\nDiscrimination (AUC, 0.5 is no information, 1.0 is perfect)")
print(auc_table.round(3).to_string(index=False))

# %%
tail_table.round(4).to_csv(TABLES / "tail_quantiles.csv", index=False)
probit_table.round(4).to_csv(TABLES / "recession_probit.csv", index=False)
auc_table.round(4).to_csv(TABLES / "recession_auc.csv", index=False)
print(f"\nSaved tables to {TABLES.relative_to(ROOT)}")
