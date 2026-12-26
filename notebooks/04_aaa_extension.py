# %%
"""Aaa extension: the Baa method applied to the Aaa spread, then a two-band portfolio.

Steps
1. Estimate the Aaa distributed-lag response to unemployment (post-1980, pre-1980, full).
2. Measure Aaa spread widening in each recession episode.
3. Apply the same three scenarios as the Baa stress test (mild, moderate, severe) to Aaa.
4. Combine Aaa and Baa expected loss into a two-band portfolio.

Assumptions
- Portfolio weights are inputs, not estimates. Change WEIGHTS to test other mixes.
- LGD is shared by both bands (0.624), as in notebooks/03_expected_loss.py.
- Episode ratios for Aaa come from only seven recessions, and Aaa spreads are small, so the
  Aaa ratios are noisy. Read them as indicative.
- The Aaa mild scenario is not estimated directly: the Aaa distributed-lag response is not
  significant. It is the Baa mild change scaled by the ratio of the median Aaa and Baa episode
  widening per point, with the confidence interval scaled the same way.

Run from the project root: python notebooks/04_aaa_extension.py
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

LAGS = 12
UNRATE_SHOCK = 2.0   # percentage points, as in the Baa stress test
EAD = 100.0
LGD = 0.624
Z_95 = 1.96
MIN_UNRATE_CHANGE = 0.5   # episodes with a smaller unemployment rise give unstable ratios and are skipped
WEIGHTS = {"aaa": 0.5, "baa": 0.5}   # portfolio weights, assumption

RECESSIONS = [
    ("1973-11-30", "1975-03-31"),
    ("1980-01-31", "1980-07-31"),
    ("1981-07-31", "1982-11-30"),
    ("1990-07-31", "1991-03-31"),
    ("2001-03-31", "2001-11-30"),
    ("2007-12-31", "2009-06-30"),
    ("2020-02-29", "2020-04-30"),
]

# %%
panel = pd.read_csv(PANEL, index_col="month_end", parse_dates=True)


def cumulative_response(spread: pd.Series, unrate: pd.Series, start=None, end=None):
    """Distributed-lag level regression. Returns cumulative effect, SE, p-value, n."""
    data = pd.DataFrame({"spread": spread, "unrate": unrate})
    for k in range(LAGS + 1):
        data[f"unrate_L{k}"] = unrate.shift(k)
    data = data.dropna()
    if start is not None:
        data = data.loc[start:]
    if end is not None:
        data = data.loc[:end]
    regressors = [f"unrate_L{k}" for k in range(LAGS + 1)]
    res = sm.OLS(data["spread"], sm.add_constant(data[regressors])).fit(
        cov_type="HAC", cov_kwds={"maxlags": 24}
    )
    weights = np.zeros(len(res.params))
    for k in range(LAGS + 1):
        weights[res.params.index.get_loc(f"unrate_L{k}")] = 1.0
    test = res.t_test(weights)
    return {
        "cum": float(np.squeeze(test.effect)),
        "se": float(np.squeeze(test.sd)),
        "p": float(np.squeeze(test.pvalue)),
        "n": int(res.nobs),
    }


def episode_table(spread: pd.Series, unrate: pd.Series) -> pd.DataFrame:
    rows = []
    for start, end in RECESSIONS:
        start_ts, end_ts = pd.Timestamp(start), pd.Timestamp(end)
        pre = spread.loc[:start_ts - pd.DateOffset(months=1)].dropna()
        window = spread.loc[start_ts:end_ts].dropna()
        u_pre = unrate.loc[:start_ts - pd.DateOffset(months=1)].dropna()
        u_peak = unrate.loc[start_ts:end_ts].dropna()
        if pre.empty or window.empty or u_pre.empty or u_peak.empty:
            continue
        widening = window.max() - pre.iloc[-1]
        u_change = u_peak.max() - u_pre.iloc[-1]
        if u_change < MIN_UNRATE_CHANGE:
            continue
        rows.append({
            "recession_start": start_ts.strftime("%Y-%m"),
            "widening_pp": widening,
            "unrate_change_pp": u_change,
            "widening_per_point": widening / u_change,
        })
    return pd.DataFrame(rows)


# %%
aaa_full = cumulative_response(panel["spread_aaa"], panel["UNRATE"])
aaa_post = cumulative_response(panel["spread_aaa"], panel["UNRATE"], start="1980-01-01")
aaa_pre = cumulative_response(panel["spread_aaa"], panel["UNRATE"], end="1979-12-31")

print("Aaa cumulative response to a 1 point rise in unemployment (distributed lag, 12 months)")
for label, r in [("Full, 1954 onward", aaa_full), ("Pre-1980", aaa_pre), ("Post-1980", aaa_post)]:
    print(f"  {label:<20} n = {r['n']:<4} {r['cum']:.3f} pp (SE {r['se']:.3f}, p = {r['p']:.4f})")

aaa_episodes = episode_table(panel["spread_aaa"], panel["UNRATE"])
if aaa_episodes.empty:
    raise ValueError("No recession episode has an unemployment rise of at least "
                     f"{MIN_UNRATE_CHANGE} pp; check the panel's UNRATE column.")
print("\nAaa spread widening in each recession:")
print(aaa_episodes.round(3).to_string(index=False))

# %%
baa_spread = panel["spread_baa"].dropna()
aaa_spread = panel["spread_aaa"].dropna()
baa_base = baa_spread.iloc[-1]
aaa_base = aaa_spread.iloc[-1]
base_date = aaa_spread.index[-1].date()

baa_post = cumulative_response(panel["spread_baa"], panel["UNRATE"], start="1980-01-01")
baa_episodes = episode_table(panel["spread_baa"], panel["UNRATE"])
baa_mild = baa_post["cum"] * UNRATE_SHOCK
baa_mild_half = Z_95 * baa_post["se"] * UNRATE_SHOCK

# Aaa mild: Baa mild scaled by the ratio of median episode widening, Aaa to Baa
aaa_to_baa_ratio = aaa_episodes["widening_per_point"].median() / baa_episodes["widening_per_point"].median()
aaa_mild = aaa_to_baa_ratio * baa_mild
aaa_mild_half = aaa_to_baa_ratio * baa_mild_half
aaa_moderate = aaa_episodes["widening_per_point"].median() * UNRATE_SHOCK
aaa_severe = aaa_episodes["widening_per_point"].max() * UNRATE_SHOCK

aaa_scenarios = pd.DataFrame({
    "scenario": ["baseline", "mild", "moderate", "severe"],
    "aaa_change_pp": [0.0, aaa_mild, aaa_moderate, aaa_severe],
})
aaa_scenarios["aaa_spread_pp"] = aaa_base + aaa_scenarios["aaa_change_pp"]
aaa_scenarios["ci_low_pp"] = [np.nan, aaa_mild - aaa_mild_half, np.nan, np.nan]
aaa_scenarios["ci_high_pp"] = [np.nan, aaa_mild + aaa_mild_half, np.nan, np.nan]

print(f"\nAaa baseline spread at {base_date}: {aaa_base:.2f} pp")
print(aaa_scenarios.round(3).to_string(index=False))

# %%
# Baa scenario changes: same definitions as notebooks/02_stress_test.py, recomputed from the panel
baa_changes = {
    "baseline": 0.0,
    "mild": baa_mild,
    "moderate": baa_episodes["widening_per_point"].median() * UNRATE_SHOCK,
    "severe": baa_episodes["widening_per_point"].max() * UNRATE_SHOCK,
}
aaa_changes = dict(zip(aaa_scenarios["scenario"], aaa_scenarios["aaa_change_pp"]))

# %%
records = []
for name in ["baseline", "mild", "moderate", "severe"]:
    spread = {"aaa": aaa_base + aaa_changes[name], "baa": baa_base + baa_changes[name]}
    el_per_band = {band: (spread[band] / 100) * EAD for band in spread}   # PD x LGD x EAD, PD = spread / LGD
    el_portfolio = sum(WEIGHTS[b] * el_per_band[b] for b in WEIGHTS)
    records.append({
        "scenario": name,
        "aaa_spread_pp": spread["aaa"],
        "baa_spread_pp": spread["baa"],
        "el_aaa_per_100": el_per_band["aaa"],
        "el_baa_per_100": el_per_band["baa"],
        "el_portfolio_per_100": el_portfolio,
    })
portfolio = pd.DataFrame(records)
portfolio["el_increase_per_100"] = portfolio["el_portfolio_per_100"] - portfolio.loc[0, "el_portfolio_per_100"]

print(f"\nTwo-band portfolio (Aaa {WEIGHTS['aaa']:.0%}, Baa {WEIGHTS['baa']:.0%}), EAD {EAD:.0f}, LGD {LGD:.0%}")
print(portfolio.round(3).to_string(index=False))

# %%
aaa_scenarios.round(4).to_csv(TABLES / "aaa_stress_test.csv", index=False)
aaa_episodes.round(4).to_csv(TABLES / "aaa_recession_episodes.csv", index=False)
portfolio.round(4).to_csv(TABLES / "portfolio_expected_loss.csv", index=False)
print(f"\nSaved tables to {TABLES.relative_to(ROOT)}")
