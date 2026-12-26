# Data Sources

All series are retrieved from FRED (Federal Reserve Bank of St. Louis) through its public CSV download endpoint. No API key is required.

Coverage dates are the first and last observations in the downloaded files, as recorded on 26 December 2026.

| Series ID | Description | Frequency | Coverage |
|---|---|---|---|
| BAMLC0A0CM | ICE BofA US Corporate Index OAS | Daily | Rolling 3 years (FRED limit) |
| BAMLC0A1CAAA | ICE BofA AAA US Corporate OAS | Daily | Rolling 3 years (FRED limit) |
| BAMLC0A2CAA | ICE BofA AA US Corporate OAS | Daily | Rolling 3 years (FRED limit) |
| BAMLC0A3CA | ICE BofA A US Corporate OAS | Daily | Rolling 3 years (FRED limit) |
| BAMLC0A4CBBB | ICE BofA BBB US Corporate OAS | Daily | 2023-12-26 to 2026-12-23 |
| BAMLH0A0HYM2 | ICE BofA US High Yield OAS | Daily | Rolling 3 years (FRED limit) |
| BAMLH0A3HYC | ICE BofA CCC and Lower US High Yield OAS | Daily | Rolling 3 years (FRED limit) |
| DGS10 | 10-year Treasury constant maturity yield | Daily | 1962-01-02 to 2026-12-22 |
| DGS2 | 2-year Treasury constant maturity yield | Daily | 1976-06-01 to 2026-12-22 |
| UNRATE | Unemployment rate | Monthly | 1948-01-01 to 2026-11-01 |
| DAAA | Moody's Seasoned Aaa corporate bond yield | Daily | 1983-01-03 to 2026-12-23 |
| DBAA | Moody's Seasoned Baa corporate bond yield | Daily | 1986-01-02 to 2026-12-23 |
| AAA | Moody's Seasoned Aaa corporate bond yield | Monthly | 1919-01-01 to 2026-11-01 |
| BAA | Moody's Seasoned Baa corporate bond yield | Monthly | 1919-01-01 to 2026-11-01 |
| GS20 | 20-year Treasury constant maturity yield | Monthly | 1953-04-01 to 2025-12-01 (FRED table; confirm after download) |

**Why two sources for spreads.** The ICE BofA series give five rating bands but only about three years of history on FRED. The Moody's series give two rating bands (Aaa and Baa) and cover several decades, including the 2008 and 2020 downturns. The stress test relies on the Moody's series for its long history, and uses the ICE series as a recent check.

## Loss given default (not from FRED)

Used in `notebooks/03_expected_loss.py` and `notebooks/04_aaa_extension.py`.

| Quantity | Value | Period | Source |
|---|---|---|---|
| Senior unsecured recovery, issuer-weighted | about 38% | 1982 to 2014 | Moody's long-run average, as summarised in lecture notes by Jun Pan (MIT Sloan). |
| Constant Moody's LGD | 0.624 | 1983 to 2015 | Berndt et al. internet appendix, *Corporate Credit Risk Premia* (NBER w24213), which uses one minus Moody's issuer-weighted senior unsecured recovery rate. |

The scripts use LGD = 0.624. The earlier 45% was a common convention, not a Moody's figure. The NBER figure is the primary source. Because expected loss equals spread times exposure under the implied-PD mapping, changing LGD alters the implied PD and the historical comparison, but not the scenario increases.

## Historical default rates (not from FRED)

Used to compare the implied PD in `notebooks/03_expected_loss.py` with realised one-year default experience.

| Quantity | Value | Period | Source |
|---|---|---|---|
| Baa average one-year default rate | 0.18% (mean) | 1970 to 2006 | Moody's Special Comment, *Confidence Intervals for Corporate Default Rates* (2006), table of mean one-year default rates by rating |
| Baa average annual default rate | 0.26% | 1920 to 2023 | Moody's Annual Default Study 2023, as summarised by Capital Advisors Group. Check against the Moody's report before citing in a final write-up. |

The 1970 to 2006 figure is the primary source and is used in the comparison. The 1920 to 2023 figure is a longer-run check. Both are issuer-weighted. Neither is a spread, so they are not affected by the GS20 bridge.

**Retrieval date:** recorded in each run of `src/fetch_fred.py` (see `data/raw/retrieval_log.txt`).

**Terms of use:** FRED data is free for research use. ICE BofA and Moody's data are subject to FRED's redistribution terms, so check the terms on each series page before republishing raw series. The repository stores code, not the raw files.
