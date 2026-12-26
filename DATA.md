# Data Sources

All series are retrieved from FRED (Federal Reserve Bank of St. Louis) through its public CSV download endpoint. No API key is required.

| Series ID | Description | Frequency |
|---|---|---|
| BAMLC0A0CM | ICE BofA US Corporate Index OAS | Daily |
| BAMLC0A1CAAA | ICE BofA AAA US Corporate OAS | Daily |
| BAMLC0A2CAA | ICE BofA AA US Corporate OAS | Daily |
| BAMLC0A3CA | ICE BofA A US Corporate OAS | Daily |
| BAMLC0A4CBBB | ICE BofA BBB US Corporate OAS | Daily |
| BAMLH0A0HYM2 | ICE BofA US High Yield OAS | Daily |
| BAMLH0A3HYC | ICE BofA CCC and Lower US High Yield OAS | Daily |
| DGS10 | 10-year Treasury constant maturity yield | Daily |
| DGS2 | 2-year Treasury constant maturity yield | Daily |
| UNRATE | Unemployment rate | Monthly |

**Retrieval date:** recorded in each run of `src/fetch_fred.py` (see `data/raw/retrieval_log.txt`).

**Terms of use:** FRED data is free for research use. ICE BofA index data is subject to FRED's redistribution terms, so check FRED's current terms before republishing the raw series. The repository stores code, not the raw files.

**Licence check:** confirm the ICE series terms on the FRED series page before publishing, since index licensing can differ from the general FRED terms.
