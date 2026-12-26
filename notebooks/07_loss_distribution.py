# %%
"""Simulated distribution of 12-month expected loss on the two-band portfolio.

Method (historical simulation with a linear spread model)
1. Estimate, for each band, the 12-month spread change as a function of the 12-month
   unemployment change: dy = a + b * du + e.
2. Draw rows of (du, e_aaa, e_baa) from history, so that the joint behaviour of the two
   bands and their residuals is preserved.
3. Build simulated 12-month spreads: baseline + a + b * du + e, floored at zero.
4. Convert each band's spread into expected loss (PD x LGD x EAD, with PD = spread / LGD),
   and combine the bands with the portfolio weights.
5. Summarise the distribution: mean, median, 95th and 99th percentiles, expected shortfall
   at 95% (the mean of the worst 5% of outcomes), and the probability of exceeding the
   moderate and severe scenario increases from notebooks/04_aaa_extension.py.

Two distributions are reported
- Unconditional: every historical 12-month window is equally likely.
- Recession-conditioned: only windows with an unemployment rise of at least 2 pp.

Assumptions: the linear model holds at the current spread level, the historical windows
represent future conditions, and the portfolio weights and LGD are the same as in notebooks/04.

Run from the project root: python notebooks/07_loss_distribution.py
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
N_DRAWS = 20000
SEED = 7
EAD = 100.0
LGD = 0.624
WEIGHTS = {"aaa": 0.5, "baa": 0.5}
RECESSION_UNRATE_RISE = 2.0
BANDS = ["aaa", "baa"]
MODERATE_INCREASE = 0.544   # two-band moderate scenario, from notebooks/04_aaa_extension.py
SEVERE_INCREASE = 0.917     # two-band severe scenario, from notebooks/04_aaa_extension.py

RNG = np.random.default_rng(SEED)

panel = pd.read_csv(PANEL, index_col="month_end", parse_dates=True)
spreads = {"aaa": panel["spread_aaa"], "baa": panel["spread_baa"]}
base = {band: spreads[band].dropna().iloc[-1] for band in BANDS}

# %% [markdown]
# ## 1. Historical 12-month changes and the spread model

# %%
changes = pd.DataFrame({
    "du": panel["UNRATE"] - panel["UNRATE"].shift(HORIZON),
    **{f"dy_{band}": spreads[band] - spreads[band].shift(HORIZON) for band in BANDS},
}).dropna()

fits = {}
for band in BANDS:
    fits[band] = sm.OLS(changes[f"dy_{band}"], sm.add_constant(changes["du"])).fit()
    print(f"{band.upper()}: intercept {fits[band].params['const']:.3f}, "
          f"slope {fits[band].params['du']:.3f} pp per point (R2 {fits[band].rsquared:.3f})")

residuals = pd.DataFrame({band: fits[band].resid.to_numpy() for band in BANDS}, index=changes.index)
du_hist = changes["du"].to_numpy()
print(f"Historical windows: {len(changes)}, from {changes.index[0].date()} to {changes.index[-1].date()}")
print(f"Windows with an unemployment rise of at least {RECESSION_UNRATE_RISE} pp: "
      f"{int((du_hist >= RECESSION_UNRATE_RISE).sum())}")

# %% [markdown]
# ## 2. Simulation

# %%
def simulate(mask: np.ndarray) -> pd.DataFrame:
    pool = np.flatnonzero(mask)
    pick = RNG.choice(pool, N_DRAWS, replace=True)
    du_draw = du_hist[pick]
    sim = {}
    for band in BANDS:
        mean_change = fits[band].params["const"] + fits[band].params["du"] * du_draw
        spread_end = np.maximum(base[band] + mean_change + residuals[band].to_numpy()[pick], 0.0)
        sim[band] = spread_end
    spread_port = sum(WEIGHTS[b] * sim[b] for b in BANDS)
    out = pd.DataFrame({f"spread_{b}": sim[b] for b in BANDS})
    out["spread_portfolio"] = spread_port
    for band in BANDS:
        out[f"el_{band}"] = sim[band] / 100 * EAD            # PD x LGD x EAD with PD = spread / LGD
    out["el_portfolio"] = spread_port / 100 * EAD
    return out


def summarise(draws: pd.DataFrame, baseline_el: float, label: str) -> list:
    rows = []
    for name in [f"el_{b}" for b in BANDS] + ["el_portfolio"]:
        x = draws[name].to_numpy()
        p95 = np.percentile(x, 95)
        rows.append({
            "sample": label,
            "measure": name.replace("el_", ""),
            "baseline": baseline_el if name == "el_portfolio" else (base[name[3:]] / 100 * EAD),
            "mean": x.mean(),
            "median": np.median(x),
            "p95": p95,
            "p99": np.percentile(x, 99),
            "es95": x[x >= p95].mean(),
        })
    port_increase = draws["el_portfolio"].to_numpy() - baseline_el
    rows[-1]["prob_increase_above_moderate"] = float((port_increase > MODERATE_INCREASE).mean())
    rows[-1]["prob_increase_above_severe"] = float((port_increase > SEVERE_INCREASE).mean())
    return rows


baseline_port_el = sum(WEIGHTS[b] * base[b] for b in BANDS) / 100 * EAD

unconditional = simulate(np.ones(len(du_hist), dtype=bool))
conditional = simulate(du_hist >= RECESSION_UNRATE_RISE)

summary = pd.DataFrame(
    summarise(unconditional, baseline_port_el, "unconditional")
    + summarise(conditional, baseline_port_el, "recession-conditioned")
)

# %% [markdown]
# ## 3. Results

# %%
print(f"\nBaseline portfolio expected loss per 100: {baseline_port_el:.3f}")
print(f"Simulated draws: {N_DRAWS}, recession-conditioned draws use windows with a rise of at least "
      f"{RECESSION_UNRATE_RISE} pp")
print(summary.round(3).to_string(index=False))

# %%
summary.round(4).to_csv(TABLES / "loss_distribution.csv", index=False)
print(f"\nSaved {(TABLES / 'loss_distribution.csv').relative_to(ROOT)}")
