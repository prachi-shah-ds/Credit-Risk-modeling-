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
   GS20 has a break from 1987 to 1993; that window is filled from the 10-year spread
   with an offset estimated on overlapping months, and flagged in bridged_flag.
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


GS20_BREAK_START = pd.Timestamp("1987-01-31")
GS20_BREAK_END = pd.Timestamp("1993-09-30")


def bridge(main: pd.Series, fallback: pd.Series) -> tuple:
    """Fill the GS20 break with the fallback spread, shifted by the average gap.

    The offset is the mean of (main minus fallback) over months outside the break
    where both are observed. Returns the filled series and the offset.
    """
    in_break = (main.index >= GS20_BREAK_START) & (main.index <= GS20_BREAK_END)
    both = main.notna() & fallback.notna() & ~in_break
    offset = float((main[both] - fallback[both]).mean())
    filled = main.copy()
    filled[in_break] = fallback[in_break] + offset
    return filled, offset


def build_panel() -> pd.DataFrame:
    frames = [to_month_end(read_fred(sid), daily=True) for sid in DAILY]
    frames += [to_month_end(read_fred(sid), daily=False) for sid in MONTHLY]
    panel = pd.concat(frames, axis=1).sort_index()
    panel = panel.loc[panel.index >= "1919-01-31"]

    # Robustness: same yields minus 10-year Treasury
    panel["spread_aaa_10y"] = panel["AAA"] - panel["DGS10"]
    panel["spread_baa_10y"] = panel["BAA"] - panel["DGS10"]

    # Main spreads: Moody's yield minus 20-year Treasury (maturity-matched).
    # GS20 has a break from January 1987 to September 1993. Inside that window the
    # 10-year spread is used, shifted by the average 20-year minus 10-year difference
    # in the months where both are observed, so the level stays comparable.
    panel["spread_aaa_raw"] = panel["AAA"] - panel["GS20"]
    panel["spread_baa_raw"] = panel["BAA"] - panel["GS20"]
    panel["spread_aaa"], aaa_offset = bridge(panel["spread_aaa_raw"], panel["spread_aaa_10y"])
    panel["spread_baa"], baa_offset = bridge(panel["spread_baa_raw"], panel["spread_baa_10y"])
    panel["bridged_flag"] = panel["spread_baa_raw"].isna() & panel["spread_baa"].notna()
    print(f"\nBridge offset (20-year minus 10-year, percentage points): "
          f"Aaa {aaa_offset:.3f}, Baa {baa_offset:.3f}")
    print(f"Months bridged in the GS20 break: {int(panel['bridged_flag'].sum())}")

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
