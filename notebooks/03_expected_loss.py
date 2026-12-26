# %%
"""Expected loss on a sample Baa portfolio under baseline and the three stress scenarios.

Method
- Portfolio: one rating band (Moody's Baa), notional 100 per unit of exposure. The stress
  coefficients were estimated on the Baa spread, so other bands need their own estimates.
- LGD: a fixed assumption (senior unsecured), not estimated from the data.
- PD: implied from the spread, PD = spread / LGD. Spreads include a risk premium, so this
  is a risk-neutral upper bound on default probability, not a forecast of defaults.
- Expected loss (1 year) = PD x LGD x EAD. With this mapping, EL equals the spread times
  EAD, so the output shows the scenario widening in money terms.

Run from the project root: python notebooks/03_expected_loss.py
Requires data/processed/monthly_panel.csv and reports/tables/stress_test.csv.
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "monthly_panel.csv"
STRESS = ROOT / "reports" / "tables" / "stress_test.csv"
OUT = ROOT / "reports" / "tables" / "expected_loss.csv"

EAD = 100.0   # exposure per unit of notional
LGD = 0.45    # loss given default, assumption

# %%
panel = pd.read_csv(PANEL, index_col=0, parse_dates=True)
spread_series = panel["spread_baa"].dropna()
baseline_pp = spread_series.iloc[-1]
baseline_date = spread_series.index[-1].date()

stress = pd.read_csv(STRESS)
scenario_changes = dict(zip(stress["scenario"], stress["spread_change_pp"]))

# %%
rows = [("baseline", 0.0)] + [(name, scenario_changes[name]) for name in ["mild", "moderate", "severe"]]
records = []
for name, change_pp in rows:
    spread_pp = baseline_pp + change_pp
    pd_annual = (spread_pp / 100) / LGD           # spread in pp -> decimal, then divide by LGD
    el = pd_annual * LGD * EAD                    # equals spread_pp / 100 * EAD
    records.append(
        {
            "scenario": name,
            "spread_pp": spread_pp,
            "implied_pd_pct": pd_annual * 100,
            "expected_loss_per_100": el,
            "el_increase_per_100": el - (baseline_pp / 100) * EAD,
        }
    )

result = pd.DataFrame(records)

# %%
print(f"Baa portfolio, EAD {EAD:.0f}, LGD {LGD:.0%}, baseline spread at {baseline_date}: {baseline_pp:.2f} pp")
print(result.round(3).to_string(index=False))

OUT.parent.mkdir(parents=True, exist_ok=True)
result.round(4).to_csv(OUT, index=False)
print(f"\nSaved {OUT.relative_to(ROOT)}")
