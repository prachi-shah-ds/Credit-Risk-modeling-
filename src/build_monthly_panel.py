"""Build a monthly panel of corporate spreads, Treasury yields, and unemployment.

Reads the raw FRED CSV files in data/raw/ (never edited) and writes
data/processed/monthly_panel.csv.

Method
------
1. Each series is read and missing values (FRED marks them with ".") are dropped.
2. Daily series are averaged within each calendar month.
3. Monthly series are kept as published, indexed to month-end.
4. Main spreads are the Moody's corporate yield minus the 20-year Treasury (GS20).
   GS20 is used because Moody's yields refer to bonds with 20 or more years to maturity.
   Spreads over the 10-year Treasury (DGS10) are kept as a robustness check.
5. The modelling panel stops at MODEL_END, because December 2026 is a partial month
   for the daily series and the monthly series end in November.
6. A coverage report is printed so gaps are visible before modelling.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

MODEL_END = pd.Timestamp("2026-11-30")

DAILY = ["DAAA", "DBAA", "DGS10", "DGS2",
         "BAMLC0A1CAAA", "BAMLC0A2CAA", "BAMLC0A3CA", "BAMLC0A4CBBB",
         "BAMLH0A0HYM2", "BAMLH0A3HYC", "BAMLC0A0CM"]
MONTHLY = ["AAA", "BAA", "UNRATE", "GS20"]


def read_fred(series_id: str) -> pd.Series:
    """Return a numeric series indexed by date, with missing values removed."""
    path = RAW_DIR / f"{series_id}.csv"
    raw = pd.read_csv(path, na_values=["."])
    date_col = raw.columns[0]
    value_col = raw.columns[1]
    data = raw[[date_col, value_col]].dropna()
    data[date_col] = pd.to_datetime(data[date_col])
    return data.set_index(date_col)[value_col].astype(float).rename(series_id)


def to_month_end(series: pd.Series, daily: bool) -> pd.Series:
    """Average daily observations within each month; index monthly series to month-end."""
    if daily:
        return series.resample("ME").mean()
    monthly = series.copy()
    monthly.index = monthly.index.to_period("M").to_timestamp("M")
    return monthly


def build_panel() -> pd.DataFrame:
    frames = [to_month_end(read_fred(sid), daily=True) for sid in DAILY]
    frames += [to_month_end(read_fred(sid), daily=False) for sid in MONTHLY]
    panel = pd.concat(frames, axis=1).sort_index()
    panel = panel.loc[panel.index >= "1919-01-31"]

    # Main spreads: Moody's yield minus 20-year Treasury (maturity-matched)
    panel["spread_aaa"] = panel["AAA"] - panel["GS20"]
    panel["spread_baa"] = panel["BAA"] - panel["GS20"]

    # Robustness: same yields minus 10-year Treasury
    panel["spread_aaa_10y"] = panel["AAA"] - panel["DGS10"]
    panel["spread_baa_10y"] = panel["BAA"] - panel["DGS10"]

    # Rating-band spreads from ICE (recent window only, daily-based monthly average)
    panel["spread_bbb_ice"] = panel["BAMLC0A4CBBB"] - panel["DGS10"]

    panel["slope_10y_2y"] = panel["DGS10"] - panel["DGS2"]

    return panel.loc[:MODEL_END]


def coverage_report(panel: pd.DataFrame) -> None:
    print("\nCoverage by series (first and last month with data, and count):")
    for col in panel.columns:
        s = panel[col].dropna()
        if s.empty:
            print(f"  {col:<16} no data")
        else:
            print(f"  {col:<16} {s.index.min():%Y-%m} to {s.index.max():%Y-%m}  n={len(s)}")


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    panel = build_panel()
    out = PROCESSED_DIR / "monthly_panel.csv"
    panel.to_csv(out, index_label="month_end")
    print(f"Wrote {out} ({len(panel)} rows, {panel.shape[1]} columns)")
    coverage_report(panel)


if __name__ == "__main__":
    main()
