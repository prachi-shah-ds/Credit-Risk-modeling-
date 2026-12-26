"""Download public FRED series to data/raw/ and log the retrieval.

Raw files are never edited. Re-running overwrites them with the latest vintage,
and the retrieval log records when each download happened.
"""
from datetime import datetime, timezone
from pathlib import Path

import requests

SERIES = [
    "BAMLC0A0CM", "BAMLC0A1CAAA", "BAMLC0A2CAA", "BAMLC0A3CA", "BAMLC0A4CBBB",
    "BAMLH0A0HYM2", "BAMLH0A3HYC", "DGS10", "DGS2", "UNRATE", "DAAA", "DBAA", "AAA", "BAA", "GS20",
]
BASE_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"


def fetch(series_id: str, timeout: int = 30) -> str:
    response = requests.get(BASE_URL.format(series_id), timeout=timeout)
    response.raise_for_status()
    return response.text


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    log_lines = []
    for series_id in SERIES:
        text = fetch(series_id)
        (RAW_DIR / f"{series_id}.csv").write_text(text, encoding="utf-8")
        n_rows = max(text.count("\n") - 1, 0)
        log_lines.append(f"{stamp}\t{series_id}\trows={n_rows}")
        print(f"{series_id}: {n_rows} rows")
    with open(RAW_DIR / "retrieval_log.txt", "a", encoding="utf-8") as log:
        log.write("\n".join(log_lines) + "\n")


if __name__ == "__main__":
    main()
