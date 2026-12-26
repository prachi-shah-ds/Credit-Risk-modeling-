# %% [markdown]
# # Exploration: corporate spreads and macro conditions
#
# Purpose: show how Moody's corporate spreads move over time and with unemployment
# and the yield slope, then estimate the sensitivities used in the stress test.
#
# Run from the project root after `python src/build_monthly_panel.py`:
#     python notebooks/01_exploration.py
#
# Standard errors are Newey-West (HAC, 12 lags) because monthly changes in spreads
# are autocorrelated. Ordinary standard errors would overstate significance.

# %%
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "monthly_panel.csv"
FIGURES = ROOT / "reports" / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

panel = pd.read_csv(PANEL, index_col="month_end", parse_dates=True)

# NBER recession dates (peak month to trough month), from the NBER business cycle chronology
RECESSIONS = [
    ("1973-11-30", "1975-03-31"),
    ("1980-01-31", "1980-07-31"),
    ("1981-07-31", "1982-11-30"),
    ("1990-07-31", "1991-03-31"),
    ("2001-03-31", "2001-11-30"),
    ("2007-12-31", "2009-06-30"),
    ("2020-02-29", "2020-04-30"),
]

# %% [markdown]
# ## 1. Spreads over time, with recessions shaded

# %%
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(panel.index, panel["spread_aaa"], label="Aaa minus 20-year Treasury", lw=1.2)
ax.plot(panel.index, panel["spread_baa"], label="Baa minus 20-year Treasury", lw=1.2)
for start, end in RECESSIONS:
    ax.axvspan(pd.Timestamp(start), pd.Timestamp(end), color="grey", alpha=0.2)
ax.set_ylabel("Spread (percentage points)")
ax.set_title("Moody's corporate spreads over the 20-year Treasury, monthly, 1953 to 2026")
ax.legend(loc="upper left")
fig.tight_layout()
fig.savefig(FIGURES / "spreads_over_time.png", dpi=150)
plt.show()

# %% [markdown]
# ## 2. Unemployment and the yield slope

# %%
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
ax1.plot(panel.index, panel["UNRATE"], color="tab:red", lw=1.2)
ax1.set_ylabel("Unemployment (%)")
ax1.set_title("Unemployment rate and 10-year minus 2-year Treasury slope")
ax2.plot(panel.index, panel["slope_10y_2y"], color="tab:green", lw=1.2)
ax2.axhline(0, color="black", lw=0.8)
ax2.set_ylabel("Slope (percentage points)")
for ax in (ax1, ax2):
    for start, end in RECESSIONS:
        ax.axvspan(pd.Timestamp(start), pd.Timestamp(end), color="grey", alpha=0.2)
fig.tight_layout()
fig.savefig(FIGURES / "unemployment_and_slope.png", dpi=150)
plt.show()

# %% [markdown]
# ## 3. Sensitivity of spread changes to macro conditions
#
# Model A: change in the Baa spread on the change in unemployment (sample from 1953).
# Model B: adds the lagged slope (sample from 1976, when the 2-year yield starts).
# Each model is estimated on the full sample and on the pre-1980 and post-1980 subsamples.

# %%
changes = pd.DataFrame({
    "d_baa": panel["spread_baa"].diff(),
    "d_unrate": panel["UNRATE"].diff(),
    "slope_lag": panel["slope_10y_2y"].shift(1),
})


def fit(data: pd.DataFrame, regressors: list, label: str) -> None:
    sample = data.dropna(subset=["d_baa"] + regressors)
    X = sm.add_constant(sample[regressors])
    result = sm.OLS(sample["d_baa"], X).fit(cov_type="HAC", cov_kwds={"maxlags": 12})
    print(f"\n{label}   n = {int(result.nobs)}   R-squared = {result.rsquared:.3f}")
    table = pd.DataFrame({
        "coef": result.params,
        "t (HAC)": result.tvalues,
        "p-value": result.pvalues,
    })
    print(table.round(4).to_string())


print("Model A: change in Baa spread on change in unemployment")
fit(changes, ["d_unrate"], "Full sample, 1953 onward")
fit(changes.loc[:"1979-12-31"], ["d_unrate"], "Pre-1980")
fit(changes.loc["1980-01-01":], ["d_unrate"], "Post-1980")

print("\nModel B: adds the lagged slope (from 1976)")
fit(changes.loc["1976-07-01":], ["d_unrate", "slope_lag"], "Full sample, 1976 onward")

# %% [markdown]
# ## Reading the output
#
# - A positive coefficient on `d_unrate` means spreads widen when unemployment rises.
#   This is the sensitivity the stress test needs.
# - A negative coefficient on `slope_lag` means spreads widen when the curve is flatter or inverted.
# - Compare the pre-1980 and post-1980 coefficients. If they differ widely, the stress
#   test should not assume one sensitivity for every period.
# - The pre-1980 sample in Model B is not estimated, because the slope data begins in 1976.

# %% [markdown]
# ## 4. Level relationship with a distributed lag
#
# Section 3 measures same-month co-movement only. Here the Baa spread level is regressed on
# unemployment at lags 0 to 12 months. The sum of the lag coefficients is the cumulative spread
# response to a sustained one-point rise in unemployment, which is the quantity the stress test needs.
#
# Spread levels are highly persistent, so these estimates are descriptive. Treat the cumulative
# figure as a central estimate for scenario design, not as a forecast.

# %%
import numpy as np

LAGS = 12
lagged = pd.DataFrame({"spread": panel["spread_baa"], "unrate": panel["UNRATE"]})
for k in range(LAGS + 1):
    lagged[f"unrate_L{k}"] = panel["UNRATE"].shift(k)
lagged = lagged.dropna()


def cumulative_response(data: pd.DataFrame, label: str) -> None:
    regressors = [f"unrate_L{k}" for k in range(LAGS + 1)]
    X = sm.add_constant(data[regressors])
    res = sm.OLS(data["spread"], X).fit(cov_type="HAC", cov_kwds={"maxlags": 24})

    # Cumulative effect: sum of the lag coefficients, tested with its own standard error
    weights = np.zeros(len(res.params))
    for k in range(LAGS + 1):
        weights[res.params.index.get_loc(f"unrate_L{k}")] = 1.0
    test = res.t_test(weights)
    cum = float(np.squeeze(test.effect))
    se = float(np.squeeze(test.sd))
    p = float(np.squeeze(test.pvalue))

    print(f"\n{label}   n = {int(res.nobs)}   R-squared = {res.rsquared:.3f}")
    print(f"Cumulative response to a 1 point rise in unemployment: "
          f"{cum:.3f} pp (SE {se:.3f}, p = {p:.4f})")
    print(pd.DataFrame({
        "coef": res.params[regressors],
        "p-value": res.pvalues[regressors],
    }).round(4).to_string())


cumulative_response(lagged, "Full sample, 1954 onward")
cumulative_response(lagged.loc[:"1979-12-31"], "Pre-1980")
cumulative_response(lagged.loc["1980-01-01":], "Post-1980")

# %% [markdown]
# ## Reading section 4
#
# - The cumulative response is the total widening in the spread after a sustained one-point rise in
#   unemployment, spread over the following twelve months.
# - For a two-point scenario, multiply the cumulative response by two, using the post-1980 figure
#   as the baseline and the pre-1980 figure as a severe sensitivity.
# - Individual lag coefficients are unstable because adjacent unemployment lags move together.
#   Interpret the sum, not the separate lags.

# %% [markdown]
# ## 5. Historical episodes: spread widening in recessions
#
# For each NBER recession, the script measures how far the Baa spread widened from the
# month before the recession began to its peak during the recession. These episodes give
# the severe scenarios, because a linear model understates widening in a financial crisis.
#
# Widening is measured on the spread over the 20-year Treasury (`spread_baa`).

# %%
episodes = []
for start, end in RECESSIONS:
    start_ts, end_ts = pd.Timestamp(start), pd.Timestamp(end)
    pre = panel.loc[:start_ts - pd.DateOffset(months=1), "spread_baa"].dropna()
    window = panel.loc[start_ts:end_ts, "spread_baa"].dropna()
    unrate_pre = panel.loc[:start_ts - pd.DateOffset(months=1), "UNRATE"].dropna()
    unrate_peak = panel.loc[start_ts:end_ts, "UNRATE"].dropna()
    if pre.empty or window.empty:
        continue
    episodes.append({
        "recession_start": start_ts.strftime("%Y-%m"),
        "pre_spread": pre.iloc[-1],
        "peak_spread": window.max(),
        "widening_pp": window.max() - pre.iloc[-1],
        "unrate_change_pp": (unrate_peak.max() - unrate_pre.iloc[-1]) if not unrate_peak.empty and not unrate_pre.empty else float("nan"),
    })

episodes_table = pd.DataFrame(episodes)
episodes_table["widening_per_point_unemployment"] = (
    episodes_table["widening_pp"] / episodes_table["unrate_change_pp"]
)
print("\nSpread widening in each recession (Baa over 20-year Treasury):")
print(episodes_table.round(3).to_string(index=False))

episodes_table.to_csv(ROOT / "reports" / "tables" / "recession_episodes.csv", index=False)

# %% [markdown]
# ## Reading section 5
#
# - `widening_pp` is the crisis-scale spread move used for the severe scenario.
# - `unrate_change_pp` shows how much unemployment rose in the same episode. Recessions with
#   a large rise in unemployment and a small spread move are informative about the linear model.
# - Episodes before 1980 may reflect different market structure and inflation conditions, so
#   compare them with the post-1980 episodes before choosing the severe case.
