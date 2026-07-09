import csv
import io
import json
import os
from pathlib import Path

import httpx

PUCT_CSV_URL = "https://www.powertochoose.org/en-us/Plan/ExportToCsv"
RAW_DIR = Path("data/raw")


def normalize_headers(headers: list[str]) -> list[str]:
    return [h.strip().strip("[]") for h in headers]


def parse_csv(csv_text: str) -> list[dict]:
    if not csv_text.strip():
        return []
    reader = csv.reader(io.StringIO(csv_text))
    try:
        raw_headers = next(reader)
    except StopIteration:
        return []
    headers = normalize_headers(raw_headers)
    plans = []
    for row in reader:
        if len(row) != len(headers):
            continue
        record = dict(zip(headers, row))
        if (
            record.get("PlanType", "").strip() == "Fixed Rate"
            and record.get("Prepaid", "").strip() == "No"
        ):
            plans.append(record)
    return plans


def download_csv() -> str:
    response = httpx.get(PUCT_CSV_URL, timeout=30, follow_redirects=True)
    response.raise_for_status()
    return response.text


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    csv_text = download_csv()
    with open(RAW_DIR / "plans.csv", "w", encoding="utf-8") as f:
        f.write(csv_text)
    plans = parse_csv(csv_text)
    with open(RAW_DIR / "plans-raw.json", "w", encoding="utf-8") as f:
        json.dump(plans, f, indent=2)
    print(f"Ingested {len(plans)} fixed-rate non-prepaid plans")


if __name__ == "__main__":
    main()
