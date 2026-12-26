# %%
"""Stress test: response of the Baa credit spread to a two-point rise in unemployment.

Three scenarios, all expressed as a change in the Baa-over-20-year spread (percentage points):

- Mild: post-1980 cumulative distributed-lag response (section 4 of 01_exploration.py),
  scaled to a two-point rise. The 95% interval uses the reported standard error.
- Moderate: median widening per point of unemployment across the recession episodes
  (section 5), scaled to a two-point rise.
- Severe: the 2007 episode ratio, the largest observed, scaled to a two-point rise.

Run from the project root: python notebooks/02_stress_test.py
Requires data/processed/monthly_panel.csv and reports/tables/recession_episodes.csv,
both produced by earlier steps.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "monthly_panel.csv"
EPISODES = ROOT / "reports" / "tables" / "recession_episodes.csv"
OUT = ROOT / "reports" / "tables" / "stress_test.csv"

UNRATE_SHOCK = 2.0  # percentage points of unemployment rise

# Post-1980 cumulative response to a one-point rise (section 4), with its standard error
MILD_PER_POINT = 0.099
MILD_SE_PER_POINT = 0.034
Z_95 = 1.96

# %%
panel = pd.read_csv(PANEL, index_col=0, parse_dates=True)
baseline = panel["spread_baa"].dropna().iloc[-1]
baseline_date = panel["spread_baa"].dropna().index[-1].date()

episodes = pd.read_csv(EPISODES)
ratios = episodes["widening_per_point_unemployment"]
moderate_per_point = ratios.median()
severe_per_point = ratios.max()
severe_episode = episodes.loc[ratios.idxmax(), "recession_start"]

# %%
mild_change = MILD_PER_POINT * UNRATE_SHOCK
mild_half_width = Z_95 * MILD_SE_PER_POINT * UNRATE_SHOCK
moderate_change = moderate_per_point * UNRATE_SHOCK
severe_change = severe_per_point * UNRATE_SHOCK

scenarios = pd.DataFrame(
    {
        "scenario": ["mild", "moderate", "severe"],
        "spread_change_pp": [mild_change, moderate_change, severe_change],
        "ci_low_pp": [mild_change - mild_half_width, None, None],
        "ci_high_pp": [mild_change + mild_half_width, None, None],
    }
)
scenarios["baseline_spread_pp"] = baseline
scenarios["stressed_spread_pp"] = scenarios["baseline_spread_pp"] + scenarios["spread_change_pp"]
scenarios["change_bp"] = scenarios["spread_change_pp"] * 100

# %%
print(f"Baseline Baa spread (20y basis) at {baseline_date}: {baseline:.2f} pp")
print(f"Unemployment shock: +{UNRATE_SHOCK:.1f} pp")
print(f"Moderate basis: median episode ratio {moderate_per_point:.3f} pp per point")
print(f"Severe basis: {severe_episode} episode ratio {severe_per_point:.3f} pp per point")
print()
print(scenarios.round(3).to_string(index=False))

OUT.parent.mkdir(parents=True, exist_ok=True)
scenarios.round(4).to_csv(OUT, index=False)
print(f"\nSaved {OUT.relative_to(ROOT)}")
