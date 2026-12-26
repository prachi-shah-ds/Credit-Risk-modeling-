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
| DGS2 | 2-year Treasury constant maturity yield | Daily | Check after download |
| UNRATE | Unemployment rate | Monthly | Check after download (from 1948) |
| DAAA | Moody's Seasoned Aaa corporate bond yield | Daily | Check after download (from 1983) |
| DBAA | Moody's Seasoned Baa corporate bond yield | Daily | Check after download |
| AAA | Moody's Seasoned Aaa corporate bond yield | Monthly | Check after download (from 1919) |
| BAA | Moody's Seasoned Baa corporate bond yield | Monthly | Check after download (from 1919) |

**Why two sources for spreads.** The ICE BofA series give five rating bands but only about three years of history on FRED. The Moody's series give two rating bands (Aaa and Baa) and cover several decades, including the 2008 and 2020 downturns. The stress test relies on the Moody's series for its long history, and uses the ICE series as a recent check.

**Retrieval date:** recorded in each run of `src/fetch_fred.py` (see `data/raw/retrieval_log.txt`).

**Terms of use:** FRED data is free for research use. ICE BofA and Moody's data are subject to FRED's redistribution terms, so check the terms on each series page before republishing raw series. The repository stores code, not the raw files.
