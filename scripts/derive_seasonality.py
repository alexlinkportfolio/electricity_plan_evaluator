import json
import os
from pathlib import Path

import httpx

EIA_API_URL = "https://api.eia.gov/v2/electricity/retail-sales/data/"
OUTPUT_PATH = Path("public/data/seasonality.json")


def fetch_eia_data(api_key: str) -> list[dict]:
    params = {
        "frequency": "monthly",
        "data[0]": "sales",
        "facets[stateid][]": "TX",
        "facets[sectorid][]": "RES",
        "sort[0][column]": "period",
        "sort[0][direction]": "desc",
        "length": "24",
        "api_key": api_key,
    }
    response = httpx.get(EIA_API_URL, params=params, timeout=30)
    response.raise_for_status()
    return response.json()["response"]["data"]


def sort_by_period(data: list[dict]) -> list[dict]:
    return sorted(data, key=lambda r: r["period"])


def compute_multipliers(last_12: list[dict]) -> list[float]:
    annual_total = sum(float(r["sales"]) for r in last_12)
    return [(float(r["sales"]) / annual_total) * 12 for r in last_12]


def main():
    api_key = os.environ["EIA_API_KEY"]
    raw_data = fetch_eia_data(api_key)

    # Drop the most recent (potentially partial) month, take the 12 before it
    sorted_data = sort_by_period(raw_data)
    last_12 = sorted_data[-13:-1]  # skip the last entry (current partial month)

    multipliers = compute_multipliers(last_12)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w") as f:
        json.dump({"all": multipliers}, f, indent=2)
    print(f"Seasonality derived from {last_12[0]['period']} to {last_12[-1]['period']}")
    print(f"Multipliers (Jan–Dec): {[round(m, 3) for m in multipliers]}")


if __name__ == "__main__":
    main()
