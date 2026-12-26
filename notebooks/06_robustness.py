# %%
"""Robustness of the headline stress inputs.

The stress test rests on four numbers: the full and post-1980 cumulative responses to unemployment,
the median recession widening per point, and the largest widening per point. This script
re-estimates each one under alternative choices, so that the report can show which findings
depend on a single episode, the GS20 bridge or the choice of benchmark.

Variants
- Baseline: Baa minus 20-year Treasury (bridged), 12-month lags, all seven recessions.
- Excluding the 2020 episode: spread observations from March to December 2020 removed, and the
  2020 recession dropped from the episode table.
- Excluding the bridged window: spread observations from January 1987 to September 1993 removed.
- Ten-year benchmark: Baa minus 10-year Treasury, which needs no bridge.
- Excluding the 2007 episode: the 2007 recession dropped from the episode table only.
- Six and eighteen lags: the distributed-lag length changed from 12 months.
- Sample from 1990: cumulative response estimated from January 1990 onward.

Run from the project root: python notebooks/06_robustness.py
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

UNRATE_SHOCK = 2.0
MIN_UNRATE_CHANGE = 0.5

RECESSIONS = [
    ("1973-11-30", "1975-03-31"),
    ("1980-01-31", "1980-07-31"),
    ("1981-07-31", "1982-11-30"),
    ("1990-07-31", "1991-03-31"),
    ("2001-03-31", "2001-11-30"),
    ("2007-12-31", "2009-06-30"),
    ("2020-02-29", "2020-04-30"),
]
PANDEMIC_WINDOW = (pd.Timestamp("2020-03-31"), pd.Timestamp("2020-12-31"))
BRIDGE_WINDOW = (pd.Timestamp("1987-01-31"), pd.Timestamp("1993-09-30"))

panel = pd.read_csv(PANEL, index_col="month_end", parse_dates=True)
UNRATE = panel["UNRATE"]


def drop_window(series: pd.Series, window) -> pd.Series:
    out = series.copy()
    if window is not None:
        out.loc[window[0]:window[1]] = np.nan
    return out


def cumulative_response(spread: pd.Series, lags: int, start=None) -> float:
    data = pd.DataFrame({"spread": spread, "unrate": UNRATE})
    for k in range(lags + 1):
        data[f"u{k}"] = UNRATE.shift(k)
    data = data.dropna()
    if start is not None:
        data = data.loc[start:]
    cols = [f"u{k}" for k in range(lags + 1)]
    res = sm.OLS(data["spread"], sm.add_constant(data[cols])).fit(
        cov_type="HAC", cov_kwds={"maxlags": 2 * lags}
    )
    weights = np.zeros(len(res.params))
    for k in range(lags + 1):
        weights[res.params.index.get_loc(f"u{k}")] = 1.0
    return float(np.squeeze(res.t_test(weights).effect))


def model_a_coefficient(spread: pd.Series) -> float:
    d = pd.DataFrame({"dy": spread.diff(), "du": UNRATE.diff()}).dropna()
    res = sm.OLS(d["dy"], sm.add_constant(d["du"])).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    return float(res.params["du"])


def episode_ratios(spread: pd.Series, recessions: list) -> pd.Series:
    ratios = []
    for start, end in recessions:
        start_ts, end_ts = pd.Timestamp(start), pd.Timestamp(end)
        pre = spread.loc[:start_ts - pd.DateOffset(months=1)].dropna()
        window = spread.loc[start_ts:end_ts].dropna()
        u_pre = UNRATE.loc[:start_ts - pd.DateOffset(months=1)].dropna()
        u_peak = UNRATE.loc[start_ts:end_ts].dropna()
        if pre.empty or window.empty or u_pre.empty or u_peak.empty:
            continue
        u_change = u_peak.max() - u_pre.iloc[-1]
        if u_change < MIN_UNRATE_CHANGE:
            continue
        ratios.append((window.max() - pre.iloc[-1]) / u_change)
    return pd.Series(ratios)


# %%
baa = panel["spread_baa"]
baa_10y = panel["spread_baa_10y"]

variants = [
    dict(name="Baseline", spread=baa, recs=RECESSIONS, lags=12, start=None),
    dict(name="Excluding 2020 episode",
         spread=drop_window(baa, PANDEMIC_WINDOW),
         recs=[r for r in RECESSIONS if r[0] != "2020-02-29"], lags=12, start=None),
    dict(name="Excluding bridged window 1987 to 1993",
         spread=drop_window(baa, BRIDGE_WINDOW), recs=RECESSIONS, lags=12, start=None),
    dict(name="Ten-year benchmark", spread=baa_10y, recs=RECESSIONS, lags=12, start=None),
    dict(name="Excluding 2007 episode",
         spread=baa, recs=[r for r in RECESSIONS if r[0] != "2007-12-31"], lags=12, start=None),
    dict(name="Six-month lags", spread=baa, recs=RECESSIONS, lags=6, start=None),
    dict(name="Eighteen-month lags", spread=baa, recs=RECESSIONS, lags=18, start=None),
    dict(name="Sample from 1990", spread=baa, recs=RECESSIONS, lags=12, start="1990-01-01"),
]

rows = []
for v in variants:
    cum_full = cumulative_response(v["spread"], v["lags"], start=v["start"])
    cum_post = cumulative_response(v["spread"], v["lags"], start="1980-01-01") if v["start"] is None else float("nan")
    ratios = episode_ratios(v["spread"], v["recs"])
    median_ratio = ratios.median()
    max_ratio = ratios.max()
    rows.append({
        "variant": v["name"],
        "cumulative_full_pp": cum_full,
        "cumulative_post1980_pp": cum_post,
        "model_a_pp_per_point": model_a_coefficient(v["spread"]),
        "median_episode_ratio": median_ratio,
        "max_episode_ratio": max_ratio,
        "mild_two_point_pp": (cum_post if v["start"] is None else cum_full) * UNRATE_SHOCK,
        "moderate_two_point_pp": median_ratio * UNRATE_SHOCK,
        "severe_two_point_pp": max_ratio * UNRATE_SHOCK,
        "episodes_used": len(ratios),
    })

robustness = pd.DataFrame(rows)

# %%
print("Robustness of the headline stress inputs (Baa spread unless stated)")
print(robustness.round(3).to_string(index=False))

baseline_row = robustness.iloc[0]
spread_of_outcomes = robustness[["mild_two_point_pp", "moderate_two_point_pp", "severe_two_point_pp"]].agg(["min", "max"])
print("\nRange across variants for the two-point scenarios (pp):")
print(spread_of_outcomes.round(3).to_string())

# %%
robustness.round(4).to_csv(TABLES / "robustness.csv", index=False)
print(f"\nSaved {(TABLES / 'robustness.csv').relative_to(ROOT)}")
