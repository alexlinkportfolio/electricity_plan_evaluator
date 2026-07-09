# Texas Energy Price Optimizer — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a static React site that ranks Texas electricity plans by true 12-month cost, backed by a Python pipeline that ingests Power to Choose data daily via GitHub Actions.

**Architecture:** A Python pipeline (GitHub Actions) downloads the PUCT CSV, parses pricing text via LLM, and commits `public/data/plans.json` to the repo. Vercel auto-deploys on every commit. The React frontend is fully static — all billing math runs client-side in TypeScript.

**Tech Stack:** Python 3.12, `anthropic`, `httpx`, `pytest` · React 18, TypeScript, Vite, Vitest, `@testing-library/react` · GitHub Actions · Vercel

---

## Phase 1 — Python Pipeline

### Task 1: Project Scaffold

**Files:**
- Create: `scripts/requirements.txt`
- Create: `.gitignore`
- Create: `tests/__init__.py`

- [ ] **Step 1: Initialize git repo and Vite project**

```bash
git init
npm create vite@latest . -- --template react-ts
npm install
```

Expected: `src/`, `index.html`, `vite.config.ts`, `package.json` created.

- [ ] **Step 2: Create Python virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

- [ ] **Step 3: Create `scripts/requirements.txt`**

```
anthropic
openai
httpx
pytest
```

- [ ] **Step 4: Install dependencies**

```bash
pip install -r scripts/requirements.txt
```

- [ ] **Step 5: Create `tests/__init__.py`**

Empty file — makes `tests/` a package so pytest discovers it.

```bash
mkdir -p tests data/raw
touch tests/__init__.py
```

- [ ] **Step 6: Create `.gitignore`**

```
.venv/
__pycache__/
*.pyc
data/raw/
.env.local
node_modules/
dist/
```

- [ ] **Step 7: Commit**

```bash
git add .
git commit -m "feat: project scaffold — vite react-ts + python env"
```

---

### Task 2: Static Data Files

**Files:**
- Create: `public/data/tdu-rates.json`
- Create: `public/data/zip-tdu-map.json`
- Create: `data/manual-corrections.json`

- [ ] **Step 1: Create `public/data/tdu-rates.json`**

```bash
mkdir -p public/data
```

```json
{
  "Oncor":       { "customer_charge": 3.42, "delivery_rate_per_kwh": 0.0386 },
  "CenterPoint": { "customer_charge": 4.39, "delivery_rate_per_kwh": 0.0374 },
  "TNMP":        { "customer_charge": 2.19, "delivery_rate_per_kwh": 0.0441 },
  "AEP Central": { "customer_charge": 3.14, "delivery_rate_per_kwh": 0.0352 },
  "AEP North":   { "customer_charge": 3.14, "delivery_rate_per_kwh": 0.0361 }
}
```

Source: PUCT-approved tariff schedules. Update manually when rates change.

- [ ] **Step 2: Create `public/data/zip-tdu-map.json`**

This covers major deregulated Texas metros. For a complete list, download PUCT service territory shapefiles from `puc.texas.gov` and extract ZIP intersections.

```json
{
  "75001": "Oncor", "75002": "Oncor", "75006": "Oncor", "75010": "Oncor",
  "75019": "Oncor", "75038": "Oncor", "75039": "Oncor", "75040": "Oncor",
  "75050": "Oncor", "75061": "Oncor", "75062": "Oncor", "75063": "Oncor",
  "75080": "Oncor", "75081": "Oncor", "75082": "Oncor", "75093": "Oncor",
  "75201": "Oncor", "75202": "Oncor", "75203": "Oncor", "75204": "Oncor",
  "75205": "Oncor", "75206": "Oncor", "75214": "Oncor", "75218": "Oncor",
  "75225": "Oncor", "75229": "Oncor", "75230": "Oncor", "75240": "Oncor",
  "75251": "Oncor", "75287": "Oncor",
  "76001": "Oncor", "76002": "Oncor", "76010": "Oncor", "76011": "Oncor",
  "76012": "Oncor", "76013": "Oncor", "76014": "Oncor", "76017": "Oncor",
  "76034": "Oncor", "76051": "Oncor", "76052": "Oncor", "76053": "Oncor",
  "76054": "Oncor", "76063": "Oncor", "76092": "Oncor", "76102": "Oncor",
  "76103": "Oncor", "76104": "Oncor", "76107": "Oncor", "76108": "Oncor",
  "76109": "Oncor", "76110": "Oncor", "76116": "Oncor", "76120": "Oncor",
  "76131": "Oncor", "76132": "Oncor", "76133": "Oncor", "76134": "Oncor",
  "76137": "Oncor", "76148": "Oncor", "76179": "Oncor",
  "77001": "CenterPoint", "77002": "CenterPoint", "77003": "CenterPoint",
  "77004": "CenterPoint", "77005": "CenterPoint", "77006": "CenterPoint",
  "77007": "CenterPoint", "77008": "CenterPoint", "77009": "CenterPoint",
  "77018": "CenterPoint", "77019": "CenterPoint", "77024": "CenterPoint",
  "77025": "CenterPoint", "77027": "CenterPoint", "77030": "CenterPoint",
  "77035": "CenterPoint", "77036": "CenterPoint", "77040": "CenterPoint",
  "77041": "CenterPoint", "77042": "CenterPoint", "77043": "CenterPoint",
  "77045": "CenterPoint", "77046": "CenterPoint", "77055": "CenterPoint",
  "77056": "CenterPoint", "77057": "CenterPoint", "77058": "CenterPoint",
  "77062": "CenterPoint", "77063": "CenterPoint", "77064": "CenterPoint",
  "77065": "CenterPoint", "77066": "CenterPoint", "77070": "CenterPoint",
  "77071": "CenterPoint", "77072": "CenterPoint", "77077": "CenterPoint",
  "77079": "CenterPoint", "77080": "CenterPoint", "77081": "CenterPoint",
  "77082": "CenterPoint", "77083": "CenterPoint", "77084": "CenterPoint",
  "77085": "CenterPoint", "77086": "CenterPoint", "77087": "CenterPoint",
  "77090": "CenterPoint", "77094": "CenterPoint", "77095": "CenterPoint",
  "77096": "CenterPoint", "77098": "CenterPoint", "77099": "CenterPoint",
  "77338": "CenterPoint", "77339": "CenterPoint", "77345": "CenterPoint",
  "77346": "CenterPoint", "77373": "CenterPoint", "77375": "CenterPoint",
  "77377": "CenterPoint", "77379": "CenterPoint", "77380": "CenterPoint",
  "77381": "CenterPoint", "77382": "CenterPoint", "77384": "CenterPoint",
  "77385": "CenterPoint", "77386": "CenterPoint", "77388": "CenterPoint",
  "77389": "CenterPoint", "77396": "CenterPoint", "77401": "CenterPoint",
  "77406": "CenterPoint", "77407": "CenterPoint", "77429": "CenterPoint",
  "77433": "CenterPoint", "77449": "CenterPoint", "77450": "CenterPoint",
  "77459": "CenterPoint", "77469": "CenterPoint", "77471": "CenterPoint",
  "77477": "CenterPoint", "77478": "CenterPoint", "77479": "CenterPoint",
  "77484": "CenterPoint", "77489": "CenterPoint", "77494": "CenterPoint",
  "77498": "CenterPoint", "77502": "CenterPoint", "77503": "CenterPoint",
  "77504": "CenterPoint", "77505": "CenterPoint", "77506": "CenterPoint",
  "77507": "CenterPoint", "77511": "CenterPoint", "77520": "CenterPoint",
  "77521": "CenterPoint", "77523": "CenterPoint", "77530": "CenterPoint",
  "77536": "CenterPoint", "77539": "CenterPoint", "77545": "CenterPoint",
  "77546": "CenterPoint", "77547": "CenterPoint", "77571": "CenterPoint",
  "77573": "CenterPoint", "77578": "CenterPoint", "77581": "CenterPoint",
  "77583": "CenterPoint", "77584": "CenterPoint", "77586": "CenterPoint",
  "77587": "CenterPoint", "77590": "CenterPoint", "77591": "CenterPoint",
  "77598": "CenterPoint",
  "78401": "AEP Central", "78402": "AEP Central", "78404": "AEP Central",
  "78405": "AEP Central", "78408": "AEP Central", "78410": "AEP Central",
  "78411": "AEP Central", "78412": "AEP Central", "78413": "AEP Central",
  "78414": "AEP Central", "78415": "AEP Central", "78416": "AEP Central",
  "78417": "AEP Central", "78418": "AEP Central", "78419": "AEP Central",
  "76501": "AEP Central", "76502": "AEP Central", "76504": "AEP Central",
  "76508": "AEP Central", "76513": "AEP Central",
  "76701": "AEP Central", "76704": "AEP Central", "76706": "AEP Central",
  "76707": "AEP Central", "76708": "AEP Central", "76710": "AEP Central",
  "76711": "AEP Central", "76712": "AEP Central",
  "79601": "AEP North", "79602": "AEP North", "79603": "AEP North",
  "79605": "AEP North", "79606": "AEP North",
  "79101": "AEP North", "79102": "AEP North", "79103": "AEP North",
  "79104": "AEP North", "79106": "AEP North", "79107": "AEP North",
  "79108": "AEP North", "79109": "AEP North", "79110": "AEP North",
  "79118": "AEP North", "79119": "AEP North", "79121": "AEP North",
  "79124": "AEP North",
  "79401": "AEP North", "79403": "AEP North", "79404": "AEP North",
  "79407": "AEP North", "79410": "AEP North", "79411": "AEP North",
  "79412": "AEP North", "79413": "AEP North", "79414": "AEP North",
  "79415": "AEP North", "79416": "AEP North", "79423": "AEP North",
  "79424": "AEP North",
  "76301": "AEP North", "76302": "AEP North", "76305": "AEP North",
  "76306": "AEP North", "76308": "AEP North", "76309": "AEP North",
  "76310": "AEP North",
  "79701": "TNMP", "79702": "TNMP", "79703": "TNMP", "79705": "TNMP",
  "79706": "TNMP", "79707": "TNMP",
  "77301": "TNMP", "77302": "TNMP", "77303": "TNMP", "77304": "TNMP",
  "77306": "TNMP", "77316": "TNMP", "77318": "TNMP", "77320": "TNMP",
  "77328": "TNMP", "77333": "TNMP", "77336": "TNMP", "77340": "TNMP",
  "77341": "TNMP", "77342": "TNMP", "77351": "TNMP", "77354": "TNMP",
  "77355": "TNMP", "77356": "TNMP", "77357": "TNMP", "77358": "TNMP",
  "77362": "TNMP", "77363": "TNMP", "77364": "TNMP", "77365": "TNMP",
  "77367": "TNMP", "77368": "TNMP", "77369": "TNMP", "77371": "TNMP",
  "77372": "TNMP", "77378": "TNMP"
}
```

- [ ] **Step 3: Create `data/manual-corrections.json`**

```json
{
  "corrections": []
}
```

- [ ] **Step 4: Commit**

```bash
git add public/data/ data/manual-corrections.json
git commit -m "feat: add static data files — tdu-rates, zip-tdu-map, corrections seed"
```

---

### Task 3: Python Billing Calculator

**Files:**
- Create: `scripts/calculator.py`
- Create: `tests/test_calculator.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_calculator.py`:

```python
import sys
sys.path.insert(0, "scripts")
from calculator import calculate_bill, calculate_annual_bill

TDU_RATES = {
    "Oncor": {"customer_charge": 3.42, "delivery_rate_per_kwh": 0.0386},
    "CenterPoint": {"customer_charge": 4.39, "delivery_rate_per_kwh": 0.0374},
}

def _plan(base=9.95, rate=0.10, credits=None, tiers=None, muf=None):
    return {
        "tdu": "Oncor",
        "pricing": {
            "base_charge": base,
            "energy_rate_per_kwh": rate,
            "min_usage_fee": muf,
            "bill_credits": credits or [],
            "tiered_rates": tiers or [],
        },
    }

def test_base_charge_and_energy_rate():
    plan = _plan(base=9.95, rate=0.10)
    # bill = 9.95 + 1000*0.10 + 3.42 + 1000*0.0386 = 9.95 + 100 + 3.42 + 38.6 = 151.97
    result = calculate_bill(1000, plan, TDU_RATES)
    assert abs(result - 151.97) < 0.01

def test_tiered_rate_applies_above_threshold():
    plan = _plan(
        base=9.95, rate=0.10,
        tiers=[{"min_kwh": 500, "max_kwh": None, "rate_per_kwh": 0.05}]
    )
    # 500 kwh at base 0.10, 500 kwh at delta (0.05-0.10)=-0.05
    # bill = 9.95 + 1000*0.10 + 500*(0.05-0.10) + TDU
    # = 9.95 + 100 - 25 + 3.42 + 38.6 = 126.97
    result = calculate_bill(1000, plan, TDU_RATES)
    assert abs(result - 126.97) < 0.01

def test_tiered_rate_with_max_kwh():
    plan = _plan(
        base=9.95, rate=0.10,
        tiers=[{"min_kwh": 500, "max_kwh": 1000, "rate_per_kwh": 0.05}]
    )
    # only 500 kwh eligible for the tier (500 to 1000)
    result = calculate_bill(1000, plan, TDU_RATES)
    assert abs(result - 126.97) < 0.01

def test_tiered_rate_does_not_apply_below_threshold():
    plan = _plan(
        base=9.95, rate=0.10,
        tiers=[{"min_kwh": 1000, "max_kwh": None, "rate_per_kwh": 0.05}]
    )
    result = calculate_bill(500, plan, TDU_RATES)
    # No tier applies. bill = 9.95 + 500*0.10 + 3.42 + 500*0.0386 = 9.95+50+3.42+19.3 = 82.67
    assert abs(result - 82.67) < 0.01

def test_bill_credit_in_range():
    plan = _plan(
        base=9.95, rate=0.10,
        credits=[{"min_kwh": 1000, "max_kwh": 2000, "credit_amount": 50.0}]
    )
    result = calculate_bill(1000, plan, TDU_RATES)
    # 151.97 - 50 = 101.97
    assert abs(result - 101.97) < 0.01

def test_bill_credit_not_applied_outside_range():
    plan = _plan(
        base=9.95, rate=0.10,
        credits=[{"min_kwh": 1000, "max_kwh": 2000, "credit_amount": 50.0}]
    )
    result = calculate_bill(500, plan, TDU_RATES)
    # credit not applied — usage 500 < min_kwh 1000
    assert abs(result - 82.67) < 0.01

def test_min_usage_fee_applies_below_threshold():
    plan = _plan(
        base=9.95, rate=0.10,
        muf={"applies_under_kwh": 1000, "fee_amount": 15.0}
    )
    result = calculate_bill(500, plan, TDU_RATES)
    # 82.67 + 15 = 97.67
    assert abs(result - 97.67) < 0.01

def test_min_usage_fee_not_applied_at_or_above_threshold():
    plan = _plan(
        base=9.95, rate=0.10,
        muf={"applies_under_kwh": 1000, "fee_amount": 15.0}
    )
    result = calculate_bill(1000, plan, TDU_RATES)
    assert abs(result - 151.97) < 0.01

def test_result_never_negative():
    plan = _plan(
        base=0, rate=0,
        credits=[{"min_kwh": 0, "max_kwh": None, "credit_amount": 999.0}]
    )
    result = calculate_bill(100, plan, TDU_RATES)
    assert result == 0.0

def test_null_pricing_fields_handled():
    plan = {
        "tdu": "Oncor",
        "pricing": {
            "base_charge": 9.95,
            "energy_rate_per_kwh": 0.10,
            "min_usage_fee": None,
            "bill_credits": None,
            "tiered_rates": None,
        }
    }
    result = calculate_bill(1000, plan, TDU_RATES)
    assert abs(result - 151.97) < 0.01

def test_calculate_annual_bill_sums_12_months():
    plan = _plan(base=0, rate=0.10)
    seasonality = {"all": [1.0] * 12}
    result = calculate_annual_bill(12000, plan, TDU_RATES, seasonality)
    assert len(result["monthly"]) == 12
    assert abs(result["total"] - sum(result["monthly"])) < 0.01

def test_calculate_annual_bill_applies_seasonality():
    plan = _plan(base=0, rate=0.10)
    # flat rate, no TDU charges, unequal curve: high summer
    curve = [0.5, 0.5, 0.5, 0.5, 1.0, 2.0, 2.0, 2.0, 1.5, 1.0, 0.5, 0.5]
    seasonality = {"all": curve}
    result = calculate_annual_bill(12000, plan, TDU_RATES, seasonality)
    # July (index 6) should be higher bill than January (index 0)
    assert result["monthly"][6] > result["monthly"][0]
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
pytest tests/test_calculator.py -v
```

Expected: `ModuleNotFoundError: No module named 'calculator'`

- [ ] **Step 3: Create `scripts/calculator.py`**

```python
def calculate_bill(usage_kwh: float, plan: dict, tdu_rates: dict) -> float:
    pricing = plan["pricing"]
    tdu = tdu_rates[plan["tdu"]]

    bill = pricing["base_charge"] + (usage_kwh * pricing["energy_rate_per_kwh"])

    for tier in pricing.get("tiered_rates") or []:
        if usage_kwh > tier["min_kwh"]:
            tier_kwh = (
                min(usage_kwh, tier["max_kwh"]) - tier["min_kwh"]
                if tier["max_kwh"] is not None
                else usage_kwh - tier["min_kwh"]
            )
            bill += tier_kwh * (tier["rate_per_kwh"] - pricing["energy_rate_per_kwh"])

    muf = pricing.get("min_usage_fee")
    if muf and usage_kwh < muf["applies_under_kwh"]:
        bill += muf["fee_amount"]

    for credit in pricing.get("bill_credits") or []:
        if usage_kwh >= credit["min_kwh"] and (
            credit["max_kwh"] is None or usage_kwh <= credit["max_kwh"]
        ):
            bill -= credit["credit_amount"]

    bill += tdu["customer_charge"] + (usage_kwh * tdu["delivery_rate_per_kwh"])
    return max(bill, 0.0)


def calculate_annual_bill(
    annual_kwh: float,
    plan: dict,
    tdu_rates: dict,
    seasonality: dict,
) -> dict:
    curve = seasonality["all"]
    monthly = [
        calculate_bill((annual_kwh / 12) * factor, plan, tdu_rates)
        for factor in curve
    ]
    return {"monthly": monthly, "total": sum(monthly)}
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
pytest tests/test_calculator.py -v
```

Expected: 13 passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/calculator.py tests/test_calculator.py
git commit -m "feat: python billing calculator with tests"
```

---

### Task 4: Ingest Script

**Files:**
- Create: `scripts/ingest.py`
- Create: `tests/test_ingest.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_ingest.py`:

```python
import sys
sys.path.insert(0, "scripts")
from ingest import parse_csv, normalize_headers

SAMPLE_CSV = """\
[IDFROM],[PlanType],[Prepaid],[RepName],[PlanName],[UtilityCode],[TermValue],[TerminationFee],[RenewableEnergyDesc],[Fees/Credits],[SpecialTerms],[enroll_url],[facts_url],[PriceKWH500],[PriceKWH1000],[PriceKWH2000]
1001,Fixed Rate,No,Reliant,Basic Choice 12,ONCOR,12,150,100% Renewable,Bill credit $50 for 1000-2000 kWh,,https://enroll.reliant.com,https://facts.reliant.com,68.50,112.00,189.00
1002,Variable Rate,No,TXU,Flex Plan,ONCOR,1,0,15%,,,https://enroll.txu.com,https://facts.txu.com,65.00,105.00,180.00
1003,Fixed Rate,Yes,Gexa,Prepaid 12,CENTERPOINT,12,0,100% Renewable,,,https://enroll.gexa.com,https://facts.gexa.com,70.00,115.00,195.00
1004,Fixed Rate,No,Gexa,Saver 12,CENTERPOINT,12,0,100% Renewable,Min usage fee $15 under 1000 kWh,,https://enroll.gexa.com/saver,https://facts.gexa.com/saver,70.00,115.00,195.00
"""

def test_normalize_headers_strips_brackets():
    headers = ["[IDFROM]", "[PlanType]", "  [Fees/Credits]  "]
    assert normalize_headers(headers) == ["IDFROM", "PlanType", "Fees/Credits"]

def test_parse_csv_keeps_only_fixed_non_prepaid():
    plans = parse_csv(SAMPLE_CSV)
    assert len(plans) == 2
    ids = [p["IDFROM"] for p in plans]
    assert "1001" in ids
    assert "1004" in ids
    assert "1002" not in ids  # Variable Rate excluded
    assert "1003" not in ids  # Prepaid excluded

def test_parse_csv_extracts_fields():
    plans = parse_csv(SAMPLE_CSV)
    plan = next(p for p in plans if p["IDFROM"] == "1001")
    assert plan["RepName"] == "Reliant"
    assert plan["PlanName"] == "Basic Choice 12"
    assert plan["UtilityCode"] == "ONCOR"
    assert plan["TermValue"] == "12"
    assert plan["PriceKWH500"] == "68.50"

def test_parse_csv_empty_returns_empty_list():
    plans = parse_csv("") 
    assert plans == []
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
pytest tests/test_ingest.py -v
```

Expected: `ModuleNotFoundError: No module named 'ingest'`

- [ ] **Step 3: Create `scripts/ingest.py`**

```python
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
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
pytest tests/test_ingest.py -v
```

Expected: 4 passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/ingest.py tests/test_ingest.py
git commit -m "feat: ingest script — download and filter PUCT CSV"
```

---

### Task 5: Seasonality Derive Script

**Files:**
- Create: `scripts/derive_seasonality.py`
- Create: `tests/test_derive_seasonality.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_derive_seasonality.py`:

```python
import sys
sys.path.insert(0, "scripts")
from derive_seasonality import compute_multipliers, sort_by_period

def test_compute_multipliers_sums_to_12():
    data = [{"period": f"2024-{i:02d}", "sales": 100.0} for i in range(1, 13)]
    result = compute_multipliers(data)
    assert abs(sum(result) - 12.0) < 0.0001

def test_compute_multipliers_uniform_sales():
    data = [{"period": f"2024-{i:02d}", "sales": 100.0} for i in range(1, 13)]
    result = compute_multipliers(data)
    for v in result:
        assert abs(v - 1.0) < 0.0001

def test_compute_multipliers_high_summer():
    # Jan=50, Jul=200, rest=100
    months = list(range(1, 13))
    sales = [50 if m == 1 else (200 if m == 7 else 100) for m in months]
    data = [{"period": f"2024-{m:02d}", "sales": float(s)} for m, s in zip(months, sales)]
    result = compute_multipliers(data)
    assert result[6] > result[0]  # July (index 6) > January (index 0)

def test_sort_by_period_orders_jan_to_dec():
    data = [
        {"period": "2024-03", "sales": 300.0},
        {"period": "2024-01", "sales": 100.0},
        {"period": "2024-02", "sales": 200.0},
    ]
    sorted_data = sort_by_period(data)
    assert sorted_data[0]["period"] == "2024-01"
    assert sorted_data[1]["period"] == "2024-02"
    assert sorted_data[2]["period"] == "2024-03"

def test_compute_multipliers_uses_12_entries():
    # 13 entries — function should only use the 12 passed in
    data = [{"period": f"2024-{i:02d}", "sales": 100.0} for i in range(1, 13)]
    result = compute_multipliers(data)
    assert len(result) == 12
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
pytest tests/test_derive_seasonality.py -v
```

Expected: `ModuleNotFoundError: No module named 'derive_seasonality'`

- [ ] **Step 3: Create `scripts/derive_seasonality.py`**

```python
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
        "facets[sectorName][]": "residential",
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
    annual_total = sum(r["sales"] for r in last_12)
    return [(r["sales"] / annual_total) * 12 for r in last_12]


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
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
pytest tests/test_derive_seasonality.py -v
```

Expected: 5 passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/derive_seasonality.py tests/test_derive_seasonality.py
git commit -m "feat: seasonality derive script from EIA API"
```

---

### Task 6: Parse Script

**Files:**
- Create: `scripts/parse.py`
- Create: `tests/test_parse.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_parse.py`:

```python
import sys
from unittest.mock import MagicMock, patch
sys.path.insert(0, "scripts")
from parse import compute_hash, parse_pricing, normalize_tdu, _parse_float, _parse_int, _parse_renewable

def test_compute_hash_same_input_same_output():
    h1 = compute_hash("Bill credit $50", "No special terms")
    h2 = compute_hash("Bill credit $50", "No special terms")
    assert h1 == h2

def test_compute_hash_different_input_different_output():
    h1 = compute_hash("Bill credit $50", "")
    h2 = compute_hash("Bill credit $100", "")
    assert h1 != h2

def test_compute_hash_none_values():
    h = compute_hash(None, None)
    assert isinstance(h, str) and len(h) == 64

def test_normalize_tdu_maps_known_codes():
    assert normalize_tdu("ONCOR") == "Oncor"
    assert normalize_tdu("CENTERPOINT") == "CenterPoint"
    assert normalize_tdu("AEP CENTRAL") == "AEP Central"
    assert normalize_tdu("AEP NORTH") == "AEP North"
    assert normalize_tdu("TNMP") == "TNMP"

def test_normalize_tdu_case_insensitive():
    assert normalize_tdu("oncor") == "Oncor"
    assert normalize_tdu("Centerpoint") == "CenterPoint"

def test_parse_pricing_valid_json_returns_verified():
    valid_json = '{"base_charge": 9.95, "energy_rate_per_kwh": 0.085, "min_usage_fee": null, "bill_credits": [], "tiered_rates": []}'
    mock_client = MagicMock()
    mock_client.messages.create.return_value.content = [MagicMock(text=valid_json)]
    pricing, status = parse_pricing("some text", mock_client, "claude-haiku-4-5", "anthropic")
    assert status == "verified"
    assert pricing["base_charge"] == 9.95

def test_parse_pricing_invalid_json_returns_pending_review():
    mock_client = MagicMock()
    mock_client.messages.create.return_value.content = [MagicMock(text="not json at all")]
    pricing, status = parse_pricing("some text", mock_client, "claude-haiku-4-5", "anthropic")
    assert status == "pending_review"
    assert pricing is None

def test_parse_pricing_missing_keys_returns_pending_review():
    incomplete = '{"base_charge": 9.95}'
    mock_client = MagicMock()
    mock_client.messages.create.return_value.content = [MagicMock(text=incomplete)]
    pricing, status = parse_pricing("some text", mock_client, "claude-haiku-4-5", "anthropic")
    assert status == "pending_review"

def test_parse_pricing_exception_returns_pending_review():
    mock_client = MagicMock()
    mock_client.messages.create.side_effect = Exception("API error")
    pricing, status = parse_pricing("some text", mock_client, "claude-haiku-4-5", "anthropic")
    assert status == "pending_review"
    assert pricing is None

def test_parse_float_handles_dollar_sign():
    assert _parse_float("$9.95") == 9.95

def test_parse_float_handles_none():
    assert _parse_float(None) is None

def test_parse_int_handles_string():
    assert _parse_int("12") == 12

def test_parse_int_handles_none():
    assert _parse_int(None) is None

def test_parse_renewable_extracts_percentage():
    assert _parse_renewable("100% Renewable") == 100
    assert _parse_renewable("15%") == 15
    assert _parse_renewable("None") is None
    assert _parse_renewable("") is None
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
pytest tests/test_parse.py -v
```

Expected: `ModuleNotFoundError: No module named 'parse'`

- [ ] **Step 3: Create `scripts/parse.py`**

```python
import hashlib
import json
import os
import re
from pathlib import Path

RAW_DIR = Path("data/raw")

SYSTEM_PROMPT = (
    "You are a pricing parser for Texas electricity plans. Extract pricing details "
    "from the text below and return ONLY valid JSON with this exact structure:\n"
    '{"base_charge": <number or null>, "energy_rate_per_kwh": <number or null>, '
    '"min_usage_fee": {"applies_under_kwh": <number>, "fee_amount": <number>} or null, '
    '"bill_credits": [{"min_kwh": <number>, "max_kwh": <number or null>, "credit_amount": <number>}], '
    '"tiered_rates": [{"min_kwh": <number>, "max_kwh": <number or null>, "rate_per_kwh": <number>}]}\n'
    "Return null for any field you cannot extract with confidence. "
    "Return empty arrays [] for lists with no items. Return only the JSON object, no explanation."
)

REQUIRED_KEYS = {"base_charge", "energy_rate_per_kwh", "min_usage_fee", "bill_credits", "tiered_rates"}

TDU_CODE_MAP = {
    "ONCOR": "Oncor",
    "CENTERPOINT": "CenterPoint",
    "AEP CENTRAL": "AEP Central",
    "AEP NORTH": "AEP North",
    "TNMP": "TNMP",
}


def compute_hash(fees_credits: str | None, special_terms: str | None) -> str:
    text = (fees_credits or "") + "|" + (special_terms or "")
    return hashlib.sha256(text.encode()).hexdigest()


def normalize_tdu(utility_code: str) -> str:
    return TDU_CODE_MAP.get(utility_code.upper().strip(), utility_code.strip())


def make_llm_client():
    provider = os.getenv("LLM_PROVIDER", "anthropic")
    if provider == "lm_studio":
        from openai import OpenAI
        client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")
        model = os.getenv("LM_STUDIO_MODEL", "local-model")
        return client, model, "lm_studio"
    import anthropic
    client = anthropic.Anthropic()
    return client, "claude-haiku-4-5", "anthropic"


def call_llm(client, model: str, provider: str, user_text: str) -> str:
    if provider == "lm_studio":
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text},
            ],
            max_tokens=500,
        )
        return response.choices[0].message.content
    response = client.messages.create(
        model=model,
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_text}],
    )
    return response.content[0].text


def parse_pricing(raw_text: str, client, model: str, provider: str) -> tuple:
    try:
        raw_response = call_llm(client, model, provider, raw_text)
        pricing = json.loads(raw_response)
        if not REQUIRED_KEYS.issubset(pricing.keys()):
            return None, "pending_review"
        return pricing, "verified"
    except Exception:
        return None, "pending_review"


def _parse_float(val) -> float | None:
    try:
        return float(str(val).replace("$", "").replace(",", "").strip())
    except (ValueError, TypeError, AttributeError):
        return None


def _parse_int(val) -> int | None:
    try:
        return int(str(val).strip())
    except (ValueError, TypeError, AttributeError):
        return None


def _parse_renewable(val: str) -> int | None:
    match = re.search(r"(\d+)", str(val))
    return int(match.group(1)) if match else None


def main():
    raw_plans = json.loads((RAW_DIR / "plans-raw.json").read_text())

    prev_parsed_path = RAW_DIR / "plans-parsed.json"
    prev_by_id: dict = {}
    if prev_parsed_path.exists():
        prev_by_id = {p["plan_id"]: p for p in json.loads(prev_parsed_path.read_text())}

    client, model, provider = make_llm_client()
    results = []
    skipped = parsed = 0

    for row in raw_plans:
        plan_id = row.get("IDFROM", "").strip()
        fees = row.get("Fees/Credits", "") or ""
        terms = row.get("SpecialTerms", "") or ""
        pricing_hash = compute_hash(fees, terms)

        if plan_id in prev_by_id and prev_by_id[plan_id].get("pricing_hash") == pricing_hash:
            results.append(prev_by_id[plan_id])
            skipped += 1
            continue

        user_text = f"Fees/Credits: {fees}\nSpecial Terms: {terms}"
        pricing, parse_status = parse_pricing(user_text, client, model, provider)
        parsed += 1

        results.append({
            "plan_id": plan_id,
            "provider_name": row.get("RepName", "").strip(),
            "plan_name": row.get("PlanName", "").strip(),
            "tdu": normalize_tdu(row.get("UtilityCode", "")),
            "term_months": _parse_int(row.get("TermValue")),
            "cancellation_fee": _parse_float(row.get("TerminationFee")),
            "renewable_pct": _parse_renewable(row.get("RenewableEnergyDesc", "")),
            "enroll_url": row.get("enroll_url", "").strip(),
            "facts_url": row.get("facts_url", "").strip(),
            "parse_status": parse_status,
            "pricing_hash": pricing_hash,
            "pricing": pricing,
            "csv_fallback": {
                "avg_500_kwh": _parse_float(row.get("PriceKWH500")),
                "avg_1000_kwh": _parse_float(row.get("PriceKWH1000")),
                "avg_2000_kwh": _parse_float(row.get("PriceKWH2000")),
            },
        })

    with open(prev_parsed_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Parsed {parsed} plans, skipped {skipped} unchanged, total {len(results)}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
pytest tests/test_parse.py -v
```

Expected: 14 passed.

- [ ] **Step 5: Commit**

```bash
git add scripts/parse.py tests/test_parse.py
git commit -m "feat: parse script — LLM pricing extraction with hash-diffing"
```

---

### Task 7: Build Plans Script

**Files:**
- Create: `scripts/build_plans.py`
- Create: `tests/test_build_plans.py`

- [ ] **Step 1: Write the failing tests**

Create `tests/test_build_plans.py`:

```python
import sys
sys.path.insert(0, "scripts")
from build_plans import apply_corrections, build_output

PARSED_PLANS = [
    {
        "plan_id": "1001",
        "provider_name": "Reliant",
        "plan_name": "Basic Choice 12",
        "tdu": "Oncor",
        "term_months": 12,
        "cancellation_fee": 150.0,
        "renewable_pct": 100,
        "enroll_url": "https://enroll.reliant.com",
        "facts_url": "https://facts.reliant.com",
        "parse_status": "pending_review",
        "pricing_hash": "abc123",
        "pricing": None,
        "csv_fallback": {"avg_500_kwh": 68.50, "avg_1000_kwh": 112.00, "avg_2000_kwh": 189.00},
    },
    {
        "plan_id": "1002",
        "provider_name": "TXU",
        "plan_name": "Secure Advantage 12",
        "tdu": "Oncor",
        "term_months": 12,
        "cancellation_fee": 200.0,
        "renewable_pct": 15,
        "enroll_url": "https://enroll.txu.com",
        "facts_url": "https://facts.txu.com",
        "parse_status": "verified",
        "pricing_hash": "def456",
        "pricing": {"base_charge": 9.95, "energy_rate_per_kwh": 0.085, "min_usage_fee": None, "bill_credits": [], "tiered_rates": []},
        "csv_fallback": {"avg_500_kwh": 65.00, "avg_1000_kwh": 105.00, "avg_2000_kwh": 180.00},
    },
]

CORRECTIONS = {
    "corrections": [
        {
            "plan_id": "1001",
            "corrected_by": "admin",
            "corrected_at": "2026-06-11T14:00:00Z",
            "pricing": {
                "base_charge": 9.95,
                "energy_rate_per_kwh": 0.079,
                "min_usage_fee": None,
                "bill_credits": [],
                "tiered_rates": [],
            },
        }
    ]
}

def test_apply_corrections_promotes_to_verified():
    result = apply_corrections(PARSED_PLANS, CORRECTIONS)
    corrected = next(p for p in result if p["plan_id"] == "1001")
    assert corrected["parse_status"] == "verified"

def test_apply_corrections_updates_pricing():
    result = apply_corrections(PARSED_PLANS, CORRECTIONS)
    corrected = next(p for p in result if p["plan_id"] == "1001")
    assert corrected["pricing"]["energy_rate_per_kwh"] == 0.079

def test_apply_corrections_leaves_unmatched_plans_unchanged():
    result = apply_corrections(PARSED_PLANS, CORRECTIONS)
    unchanged = next(p for p in result if p["plan_id"] == "1002")
    assert unchanged["parse_status"] == "verified"
    assert unchanged["pricing"]["energy_rate_per_kwh"] == 0.085

def test_apply_corrections_empty_corrections():
    result = apply_corrections(PARSED_PLANS, {"corrections": []})
    assert result[0]["parse_status"] == "pending_review"

def test_build_output_has_generated_at():
    output = build_output(PARSED_PLANS)
    assert "generated_at" in output
    assert output["generated_at"].endswith("Z")

def test_build_output_wraps_plans():
    output = build_output(PARSED_PLANS)
    assert "plans" in output
    assert len(output["plans"]) == 2

def test_build_output_plan_count_matches():
    output = build_output(PARSED_PLANS)
    assert len(output["plans"]) == len(PARSED_PLANS)
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
pytest tests/test_build_plans.py -v
```

Expected: `ModuleNotFoundError: No module named 'build_plans'`

- [ ] **Step 3: Create `scripts/build_plans.py`**

```python
import json
from datetime import datetime, timezone
from pathlib import Path

RAW_DIR = Path("data/raw")
PUBLIC_DATA_DIR = Path("public/data")


def apply_corrections(plans: list[dict], corrections_doc: dict) -> list[dict]:
    correction_map = {c["plan_id"]: c for c in corrections_doc.get("corrections", [])}
    result = []
    for plan in plans:
        if plan["plan_id"] in correction_map:
            correction = correction_map[plan["plan_id"]]
            updated = dict(plan)
            updated["pricing"] = correction["pricing"]
            updated["parse_status"] = "verified"
            result.append(updated)
        else:
            result.append(plan)
    return result


def build_output(plans: list[dict]) -> dict:
    return {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "plans": plans,
    }


def main():
    parsed_plans = json.loads((RAW_DIR / "plans-parsed.json").read_text())
    corrections_doc = json.loads(Path("data/manual-corrections.json").read_text())

    plans = apply_corrections(parsed_plans, corrections_doc)
    output = build_output(plans)

    PUBLIC_DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(PUBLIC_DATA_DIR / "plans.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(f"Built plans.json with {len(plans)} plans ({sum(1 for p in plans if p['parse_status'] == 'verified')} verified)")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
pytest tests/test_build_plans.py -v
```

Expected: 7 passed.

- [ ] **Step 5: Run all pipeline tests together**

```bash
pytest tests/ -v
```

Expected: all 39 tests pass.

- [ ] **Step 6: Commit**

```bash
git add scripts/build_plans.py tests/test_build_plans.py
git commit -m "feat: build_plans script — apply corrections and write plans.json"
```

---

### Task 8: GitHub Actions Workflow

**Files:**
- Create: `.github/workflows/update-plans.yml`

- [ ] **Step 1: Create workflow directories**

```bash
mkdir -p .github/workflows
```

- [ ] **Step 2: Create `.github/workflows/update-plans.yml`**

```yaml
name: Update Plans

on:
  schedule:
    - cron: '0 6 * * *'
  push:
    paths:
      - 'data/manual-corrections.json'
  workflow_dispatch:

jobs:
  update:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Install dependencies
        run: pip install -r scripts/requirements.txt

      - name: Run pipeline
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          EIA_API_KEY: ${{ secrets.EIA_API_KEY }}
          LLM_PROVIDER: anthropic
        run: |
          python scripts/ingest.py
          python scripts/parse.py
          python scripts/build_plans.py

      - name: Commit updated plans
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add public/data/plans.json
          git diff --staged --quiet || git commit -m "chore: update plans data [skip ci]"
          git push
```

- [ ] **Step 3: Add repo secrets in GitHub**

Navigate to your GitHub repo → Settings → Secrets and variables → Actions → New repository secret.

Add:
- `ANTHROPIC_API_KEY` — your Anthropic API key
- `EIA_API_KEY` — your EIA API key (register free at `eia.gov/opendata/register.php`)

- [ ] **Step 4: Commit**

```bash
git add .github/workflows/update-plans.yml
git commit -m "feat: github actions workflow — daily cron + corrections trigger"
```

---

### Task 9: Pipeline Smoke Test (Local)

Run the full pipeline locally to produce `public/data/plans.json` before building the frontend against it.

- [ ] **Step 1: Set local env vars**

Create `.env.local` (already gitignored):

```
LLM_PROVIDER=lm_studio
LM_STUDIO_MODEL=llama-3.1-8b-instruct
EIA_API_KEY=your_eia_key_here
```

If using LM Studio: open it, load a model (Llama 3.1 8B recommended), and start the local server on port 1234.

If not using LM Studio yet, set `LLM_PROVIDER=anthropic` and ensure `ANTHROPIC_API_KEY` is set.

- [ ] **Step 2: Run ingest**

```bash
source .venv/bin/activate
export $(cat .env.local | xargs)
python scripts/ingest.py
```

Expected: `Ingested N fixed-rate non-prepaid plans` printed. `data/raw/plans-raw.json` created.

- [ ] **Step 3: Run parse**

```bash
python scripts/parse.py
```

Expected: `Parsed N plans, skipped 0 unchanged` printed. `data/raw/plans-parsed.json` created.

- [ ] **Step 4: Run seasonality derive**

```bash
python scripts/derive_seasonality.py
```

Expected: `Seasonality derived from YYYY-MM to YYYY-MM` printed. `public/data/seasonality.json` created.

- [ ] **Step 5: Run build_plans**

```bash
python scripts/build_plans.py
```

Expected: `Built plans.json with N plans (M verified)` printed. `public/data/plans.json` created.

- [ ] **Step 6: Verify output shape**

```bash
python -c "
import json
data = json.load(open('public/data/plans.json'))
plans = data['plans']
verified = [p for p in plans if p['parse_status'] == 'verified']
pending = [p for p in plans if p['parse_status'] == 'pending_review']
print(f'Total: {len(plans)}, Verified: {len(verified)}, Pending: {len(pending)}')
print('Sample plan:', json.dumps(plans[0], indent=2)[:400])
"
```

Expected: totals printed, sample plan shows correct schema shape.

- [ ] **Step 7: Commit generated data**

```bash
git add public/data/plans.json public/data/seasonality.json
git commit -m "feat: initial plans.json from pipeline smoke test"
```

---

## Phase 2 — React Frontend

---

### Task 10: TypeScript Types

**Files:**
- Create: `src/lib/types.ts`

- [ ] **Step 1: Create `src/lib/types.ts`**

```typescript
export interface MinUsageFee {
  applies_under_kwh: number;
  fee_amount: number;
}

export interface BillCredit {
  min_kwh: number;
  max_kwh: number | null;
  credit_amount: number;
}

export interface TieredRate {
  min_kwh: number;
  max_kwh: number | null;
  rate_per_kwh: number;
}

export interface Pricing {
  base_charge: number | null;
  energy_rate_per_kwh: number | null;
  min_usage_fee: MinUsageFee | null;
  bill_credits: BillCredit[] | null;
  tiered_rates: TieredRate[] | null;
}

export interface CsvFallback {
  avg_500_kwh: number | null;
  avg_1000_kwh: number | null;
  avg_2000_kwh: number | null;
}

export type ParseStatus = "verified" | "pending_review";

export type TduName = "Oncor" | "CenterPoint" | "TNMP" | "AEP Central" | "AEP North";

export interface Plan {
  plan_id: string;
  provider_name: string;
  plan_name: string;
  tdu: TduName;
  term_months: number | null;
  cancellation_fee: number | null;
  renewable_pct: number | null;
  enroll_url: string;
  facts_url: string;
  parse_status: ParseStatus;
  pricing_hash: string;
  pricing: Pricing | null;
  csv_fallback: CsvFallback;
}

export interface PlansData {
  generated_at: string;
  plans: Plan[];
}

export interface TduRate {
  customer_charge: number;
  delivery_rate_per_kwh: number;
}

export type TduRates = Record<TduName, TduRate>;

export interface Seasonality {
  all: number[];
}

export interface AnnualBillResult {
  monthly: number[];
  total: number;
  is_estimate: boolean;
}

export interface Filters {
  contract_months: number | null;
  renewable_only: boolean;
  renewable_min_pct: number | null;
  max_etf: number | null;
}

export type UsageProfile = "small" | "medium" | "large" | "custom";

export const USAGE_KWH: Record<UsageProfile, number> = {
  small: 5000,
  medium: 9000,
  large: 14400,
  custom: 0,
};
```

- [ ] **Step 2: Commit**

```bash
git add src/lib/types.ts
git commit -m "feat: TypeScript types matching plans.json schema"
```

---

### Task 11: TypeScript Calculator

**Files:**
- Create: `src/lib/calculator.ts`
- Create: `src/lib/calculator.test.ts`

- [ ] **Step 1: Install Vitest (if not already present)**

```bash
npm install -D vitest @vitest/ui
```

Add to `vite.config.ts` inside `defineConfig`:

```typescript
test: {
  environment: "jsdom",
},
```

- [ ] **Step 2: Write the failing tests**

Create `src/lib/calculator.test.ts`:

```typescript
import { describe, it, expect } from "vitest";
import { calculateBill, calculateAnnualBill } from "./calculator";
import type { Plan, TduRates, Seasonality } from "./types";

const TDU_RATES: TduRates = {
  Oncor: { customer_charge: 3.42, delivery_rate_per_kwh: 0.0386 },
  CenterPoint: { customer_charge: 4.39, delivery_rate_per_kwh: 0.0374 },
  TNMP: { customer_charge: 2.19, delivery_rate_per_kwh: 0.0441 },
  "AEP Central": { customer_charge: 3.14, delivery_rate_per_kwh: 0.0352 },
  "AEP North": { customer_charge: 3.14, delivery_rate_per_kwh: 0.0361 },
};

function makePlan(overrides: Partial<Plan["pricing"]> = {}): Plan {
  return {
    plan_id: "test",
    provider_name: "Test",
    plan_name: "Test Plan",
    tdu: "Oncor",
    term_months: 12,
    cancellation_fee: 0,
    renewable_pct: 0,
    enroll_url: "",
    facts_url: "",
    parse_status: "verified",
    pricing_hash: "abc",
    pricing: {
      base_charge: 9.95,
      energy_rate_per_kwh: 0.10,
      min_usage_fee: null,
      bill_credits: [],
      tiered_rates: [],
      ...overrides,
    },
    csv_fallback: { avg_500_kwh: null, avg_1000_kwh: null, avg_2000_kwh: null },
  };
}

describe("calculateBill", () => {
  it("applies base charge and energy rate with TDU pass-through", () => {
    const plan = makePlan();
    // 9.95 + 1000*0.10 + 3.42 + 1000*0.0386 = 151.97
    expect(calculateBill(1000, plan, TDU_RATES)).toBeCloseTo(151.97, 1);
  });

  it("applies tiered rate delta above threshold", () => {
    const plan = makePlan({
      tiered_rates: [{ min_kwh: 500, max_kwh: null, rate_per_kwh: 0.05 }],
    });
    // 9.95 + 1000*0.10 + 500*(0.05-0.10) + 3.42 + 1000*0.0386 = 126.97
    expect(calculateBill(1000, plan, TDU_RATES)).toBeCloseTo(126.97, 1);
  });

  it("caps tiered rate at max_kwh", () => {
    const plan = makePlan({
      tiered_rates: [{ min_kwh: 500, max_kwh: 1000, rate_per_kwh: 0.05 }],
    });
    expect(calculateBill(1000, plan, TDU_RATES)).toBeCloseTo(126.97, 1);
  });

  it("does not apply tier below threshold", () => {
    const plan = makePlan({
      tiered_rates: [{ min_kwh: 1000, max_kwh: null, rate_per_kwh: 0.05 }],
    });
    // 9.95 + 500*0.10 + 3.42 + 500*0.0386 = 82.67
    expect(calculateBill(500, plan, TDU_RATES)).toBeCloseTo(82.67, 1);
  });

  it("subtracts bill credit when usage in range", () => {
    const plan = makePlan({
      bill_credits: [{ min_kwh: 1000, max_kwh: 2000, credit_amount: 50 }],
    });
    expect(calculateBill(1000, plan, TDU_RATES)).toBeCloseTo(101.97, 1);
  });

  it("does not apply credit when usage out of range", () => {
    const plan = makePlan({
      bill_credits: [{ min_kwh: 1000, max_kwh: 2000, credit_amount: 50 }],
    });
    expect(calculateBill(500, plan, TDU_RATES)).toBeCloseTo(82.67, 1);
  });

  it("adds minimum usage fee below threshold", () => {
    const plan = makePlan({
      min_usage_fee: { applies_under_kwh: 1000, fee_amount: 15 },
    });
    expect(calculateBill(500, plan, TDU_RATES)).toBeCloseTo(97.67, 1);
  });

  it("does not add minimum usage fee at threshold", () => {
    const plan = makePlan({
      min_usage_fee: { applies_under_kwh: 1000, fee_amount: 15 },
    });
    expect(calculateBill(1000, plan, TDU_RATES)).toBeCloseTo(151.97, 1);
  });

  it("result is never negative", () => {
    const plan = makePlan({
      base_charge: 0,
      energy_rate_per_kwh: 0,
      bill_credits: [{ min_kwh: 0, max_kwh: null, credit_amount: 9999 }],
    });
    expect(calculateBill(100, plan, TDU_RATES)).toBe(0);
  });

  it("handles null pricing fields gracefully", () => {
    const plan = makePlan({ bill_credits: null, tiered_rates: null, min_usage_fee: null });
    expect(calculateBill(1000, plan, TDU_RATES)).toBeCloseTo(151.97, 1);
  });
});

describe("calculateAnnualBill", () => {
  const flatSeasonality: Seasonality = { all: Array(12).fill(1.0) };

  it("returns 12 monthly values", () => {
    const plan = makePlan();
    const result = calculateAnnualBill(12000, plan, TDU_RATES, flatSeasonality);
    expect(result.monthly).toHaveLength(12);
  });

  it("total equals sum of monthly values", () => {
    const plan = makePlan();
    const result = calculateAnnualBill(12000, plan, TDU_RATES, flatSeasonality);
    const sum = result.monthly.reduce((a, b) => a + b, 0);
    expect(result.total).toBeCloseTo(sum, 2);
  });

  it("higher seasonality factor produces higher bill", () => {
    const plan = makePlan({ base_charge: 0 });
    const curve = Array(12).fill(1.0);
    curve[6] = 2.0; // July double
    curve[0] = 0.5; // January half
    const result = calculateAnnualBill(12000, plan, TDU_RATES, { all: curve });
    expect(result.monthly[6]).toBeGreaterThan(result.monthly[0]);
  });
});
```

- [ ] **Step 3: Run tests — verify they fail**

```bash
npx vitest run src/lib/calculator.test.ts
```

Expected: `Cannot find module './calculator'`

- [ ] **Step 4: Create `src/lib/calculator.ts`**

```typescript
import type { Plan, TduRates, Seasonality, AnnualBillResult } from "./types";

export function calculateBill(
  usageKwh: number,
  plan: Plan,
  tduRates: TduRates
): number {
  const pricing = plan.pricing!;
  const tdu = tduRates[plan.tdu];

  let bill =
    (pricing.base_charge ?? 0) +
    usageKwh * (pricing.energy_rate_per_kwh ?? 0);

  for (const tier of pricing.tiered_rates ?? []) {
    if (usageKwh > tier.min_kwh) {
      const tierKwh =
        tier.max_kwh !== null
          ? Math.min(usageKwh, tier.max_kwh) - tier.min_kwh
          : usageKwh - tier.min_kwh;
      bill += tierKwh * (tier.rate_per_kwh - (pricing.energy_rate_per_kwh ?? 0));
    }
  }

  const muf = pricing.min_usage_fee;
  if (muf && usageKwh < muf.applies_under_kwh) {
    bill += muf.fee_amount;
  }

  for (const credit of pricing.bill_credits ?? []) {
    if (
      usageKwh >= credit.min_kwh &&
      (credit.max_kwh === null || usageKwh <= credit.max_kwh)
    ) {
      bill -= credit.credit_amount;
    }
  }

  bill += tdu.customer_charge + usageKwh * tdu.delivery_rate_per_kwh;
  return Math.max(bill, 0);
}

export function calculateAnnualBill(
  annualKwh: number,
  plan: Plan,
  tduRates: TduRates,
  seasonality: Seasonality
): AnnualBillResult {
  const curve = seasonality.all;
  const monthly = curve.map((factor) =>
    calculateBill((annualKwh / 12) * factor, plan, tduRates)
  );
  return {
    monthly,
    total: monthly.reduce((a, b) => a + b, 0),
    is_estimate: false,
  };
}

export function estimateFromFallback(
  annualKwh: number,
  plan: Plan
): AnnualBillResult {
  const fb = plan.csv_fallback;
  const avgMonthly = annualKwh / 12;
  let monthlyEstimate: number;
  if (avgMonthly <= 500) {
    monthlyEstimate = fb.avg_500_kwh ?? 0;
  } else if (avgMonthly <= 1000) {
    const t = (avgMonthly - 500) / 500;
    monthlyEstimate =
      ((fb.avg_500_kwh ?? 0) * (1 - t)) + ((fb.avg_1000_kwh ?? 0) * t);
  } else if (avgMonthly <= 2000) {
    const t = (avgMonthly - 1000) / 1000;
    monthlyEstimate =
      ((fb.avg_1000_kwh ?? 0) * (1 - t)) + ((fb.avg_2000_kwh ?? 0) * t);
  } else {
    monthlyEstimate = fb.avg_2000_kwh ?? 0;
  }
  const monthly = Array(12).fill(monthlyEstimate);
  return { monthly, total: monthlyEstimate * 12, is_estimate: true };
}
```

- [ ] **Step 5: Run tests — verify they pass**

```bash
npx vitest run src/lib/calculator.test.ts
```

Expected: 13 passed.

- [ ] **Step 6: Commit**

```bash
git add src/lib/types.ts src/lib/calculator.ts src/lib/calculator.test.ts
git commit -m "feat: TypeScript calculator — mirrors Python billing logic"
```

---

### Task 12: PlanCard Component

**Files:**
- Create: `src/components/PlanCard.tsx`
- Create: `src/components/PlanCard.test.tsx`

- [ ] **Step 1: Install testing library**

```bash
npm install -D @testing-library/react @testing-library/jest-dom jsdom
```

Add to `vite.config.ts` test config:

```typescript
test: {
  environment: "jsdom",
  setupFiles: ["./src/test-setup.ts"],
},
```

Create `src/test-setup.ts`:

```typescript
import "@testing-library/jest-dom";
```

- [ ] **Step 2: Write the failing tests**

Create `src/components/PlanCard.test.tsx`:

```tsx
import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import PlanCard from "./PlanCard";
import type { Plan, AnnualBillResult } from "../lib/types";

const VERIFIED_PLAN: Plan = {
  plan_id: "1001",
  provider_name: "Reliant",
  plan_name: "Basic Choice 12",
  tdu: "Oncor",
  term_months: 12,
  cancellation_fee: 150,
  renewable_pct: 100,
  enroll_url: "https://enroll.reliant.com",
  facts_url: "https://facts.reliant.com",
  parse_status: "verified",
  pricing_hash: "abc",
  pricing: { base_charge: 9.95, energy_rate_per_kwh: 0.085, min_usage_fee: null, bill_credits: [], tiered_rates: [] },
  csv_fallback: { avg_500_kwh: 68.5, avg_1000_kwh: 112, avg_2000_kwh: 189 },
};

const PENDING_PLAN: Plan = { ...VERIFIED_PLAN, plan_id: "1002", parse_status: "pending_review", pricing: null };

const VERIFIED_RESULT: AnnualBillResult = {
  monthly: Array(12).fill(150),
  total: 1800,
  is_estimate: false,
};

const ESTIMATE_RESULT: AnnualBillResult = {
  monthly: Array(12).fill(160),
  total: 1920,
  is_estimate: true,
};

describe("PlanCard", () => {
  it("renders plan name and provider", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.getByText("Basic Choice 12")).toBeInTheDocument();
    expect(screen.getByText(/Reliant/)).toBeInTheDocument();
  });

  it("renders annual total for verified plan", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.getByText("$1,800")).toBeInTheDocument();
  });

  it("renders estimate badge for pending_review plan", () => {
    render(<PlanCard rank={2} plan={PENDING_PLAN} result={ESTIMATE_RESULT} />);
    expect(screen.getByText(/Estimated pricing/i)).toBeInTheDocument();
  });

  it("renders tilde prefix on estimate totals", () => {
    render(<PlanCard rank={2} plan={PENDING_PLAN} result={ESTIMATE_RESULT} />);
    expect(screen.getByText(/~\$1,920/)).toBeInTheDocument();
  });

  it("does not show estimate badge for verified plan", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.queryByText(/Estimated pricing/i)).not.toBeInTheDocument();
  });

  it("renders enroll link", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    const link = screen.getByRole("link", { name: /enroll/i });
    expect(link).toHaveAttribute("href", "https://enroll.reliant.com");
  });

  it("shows renewable percentage", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.getByText(/100%/)).toBeInTheDocument();
  });

  it("shows ETF amount", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.getByText(/\$150/)).toBeInTheDocument();
  });

  it("shows #1 Best label for rank 1", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.getByText(/#1/)).toBeInTheDocument();
  });
});
```

- [ ] **Step 3: Run tests — verify they fail**

```bash
npx vitest run src/components/PlanCard.test.tsx
```

Expected: `Cannot find module './PlanCard'`

- [ ] **Step 4: Create `src/components/PlanCard.tsx`**

```tsx
import type { Plan, AnnualBillResult } from "../lib/types";

interface Props {
  rank: number;
  plan: Plan;
  result: AnnualBillResult;
}

function fmt(n: number): string {
  return "$" + Math.round(n).toLocaleString("en-US");
}

export default function PlanCard({ rank, plan, result }: Props) {
  const isEstimate = result.is_estimate;
  const totalLabel = isEstimate ? `~${fmt(result.total)}` : fmt(result.total);
  const avgMonthly = result.total / 12;
  const avgLabel = isEstimate ? `~${fmt(avgMonthly)}` : fmt(avgMonthly);

  return (
    <div
      style={{
        border: rank === 1 ? "2px solid #2563eb" : "1px solid #e2e8f0",
        borderRadius: 10,
        padding: "14px 16px",
        display: "flex",
        alignItems: "center",
        gap: 16,
        flexWrap: "wrap",
        opacity: isEstimate ? 0.9 : 1,
        background: "#fff",
      }}
    >
      <div
        style={{
          fontSize: 11,
          fontWeight: 700,
          textTransform: "uppercase",
          color: rank === 1 ? "#2563eb" : undefined,
          opacity: rank === 1 ? 1 : 0.5,
          minWidth: 60,
        }}
      >
        #{rank}{rank === 1 ? " Best" : ""}
      </div>

      <div style={{ flex: 1, minWidth: 160 }}>
        <div style={{ fontWeight: 600, fontSize: 14 }}>{plan.plan_name}</div>
        <div style={{ fontSize: 12, opacity: 0.6 }}>
          {plan.provider_name} · {plan.term_months ?? "?"} months
        </div>
        {isEstimate && (
          <div
            style={{
              fontSize: 11,
              background: "#fef3c7",
              color: "#d97706",
              borderRadius: 4,
              padding: "2px 6px",
              display: "inline-block",
              marginTop: 4,
            }}
          >
            ⚠ Estimated pricing — under review
          </div>
        )}
      </div>

      <div style={{ display: "flex", gap: 16, flexWrap: "wrap", alignItems: "center" }}>
        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 18, fontWeight: 700 }}>{totalLabel}</div>
          <div style={{ fontSize: 11, opacity: 0.6 }}>/ yr</div>
        </div>
        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 14, fontWeight: 600 }}>{avgLabel}</div>
          <div style={{ fontSize: 11, opacity: 0.6 }}>avg/mo</div>
        </div>
        {plan.renewable_pct != null && (
          <div style={{ textAlign: "center" }}>
            <div style={{ fontSize: 13 }}>
              {plan.renewable_pct === 100 ? "🌿" : "☀️"} {plan.renewable_pct}%
            </div>
            <div style={{ fontSize: 11, opacity: 0.6 }}>renewable</div>
          </div>
        )}
        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 13 }}>
            {plan.cancellation_fee ? fmt(plan.cancellation_fee) : "$0"}
          </div>
          <div style={{ fontSize: 11, opacity: 0.6 }}>ETF</div>
        </div>
      </div>

      <a
        href={plan.enroll_url}
        target="_blank"
        rel="noopener noreferrer"
        style={{
          background: rank === 1 ? "#2563eb" : "#f1f5f9",
          color: rank === 1 ? "#fff" : "#1e293b",
          padding: "8px 16px",
          borderRadius: 6,
          textDecoration: "none",
          fontSize: 13,
          fontWeight: 600,
          whiteSpace: "nowrap",
        }}
      >
        Enroll →
      </a>
    </div>
  );
}
```

- [ ] **Step 5: Run tests — verify they pass**

```bash
npx vitest run src/components/PlanCard.test.tsx
```

Expected: 9 passed.

- [ ] **Step 6: Commit**

```bash
git add src/components/PlanCard.tsx src/components/PlanCard.test.tsx src/test-setup.ts
git commit -m "feat: PlanCard component — verified and pending_review states"
```

---

### Task 13: InputScreen Component

**Files:**
- Create: `src/components/InputScreen.tsx`
- Create: `src/components/InputScreen.test.tsx`

- [ ] **Step 1: Write the failing tests**

Create `src/components/InputScreen.test.tsx`:

```tsx
import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import InputScreen from "./InputScreen";
import type { TduName, UsageProfile } from "../lib/types";

const ZIP_TDU_MAP: Record<string, TduName> = {
  "77002": "CenterPoint",
  "75201": "Oncor",
};

describe("InputScreen", () => {
  it("renders ZIP input", () => {
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={vi.fn()} />);
    expect(screen.getByPlaceholderText(/zip code/i)).toBeInTheDocument();
  });

  it("shows TDU name after valid ZIP entry", () => {
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={vi.fn()} />);
    fireEvent.change(screen.getByPlaceholderText(/zip code/i), {
      target: { value: "77002" },
    });
    expect(screen.getByText(/CenterPoint/)).toBeInTheDocument();
  });

  it("shows error for unknown ZIP", () => {
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={vi.fn()} />);
    fireEvent.change(screen.getByPlaceholderText(/zip code/i), {
      target: { value: "99999" },
    });
    expect(screen.getByText(/not found/i)).toBeInTheDocument();
  });

  it("renders usage profile options", () => {
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={vi.fn()} />);
    expect(screen.getByText(/small apartment/i)).toBeInTheDocument();
    expect(screen.getByText(/medium home/i)).toBeInTheDocument();
    expect(screen.getByText(/large home/i)).toBeInTheDocument();
    expect(screen.getByText(/custom/i)).toBeInTheDocument();
  });

  it("calls onSubmit with zip, tdu, and annual_kwh for quick profile", () => {
    const onSubmit = vi.fn();
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={onSubmit} />);
    fireEvent.change(screen.getByPlaceholderText(/zip code/i), {
      target: { value: "75201" },
    });
    fireEvent.click(screen.getByText(/medium home/i));
    fireEvent.click(screen.getByRole("button", { name: /compare plans/i }));
    expect(onSubmit).toHaveBeenCalledWith({
      zip: "75201",
      tdu: "Oncor",
      annual_kwh: 9000,
    });
  });

  it("disables submit button when ZIP has no TDU", () => {
    render(<InputScreen zipTduMap={ZIP_TDU_MAP} onSubmit={vi.fn()} />);
    fireEvent.change(screen.getByPlaceholderText(/zip code/i), {
      target: { value: "99999" },
    });
    expect(screen.getByRole("button", { name: /compare plans/i })).toBeDisabled();
  });
});
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
npx vitest run src/components/InputScreen.test.tsx
```

Expected: `Cannot find module './InputScreen'`

- [ ] **Step 3: Create `src/components/InputScreen.tsx`**

```tsx
import { useState } from "react";
import type { TduName, UsageProfile } from "../lib/types";
import { USAGE_KWH } from "../lib/types";

interface SubmitPayload {
  zip: string;
  tdu: TduName;
  annual_kwh: number;
}

interface Props {
  zipTduMap: Record<string, TduName>;
  onSubmit: (payload: SubmitPayload) => void;
}

const PROFILES: { label: string; value: UsageProfile }[] = [
  { label: "Small apartment", value: "small" },
  { label: "Medium home", value: "medium" },
  { label: "Large home", value: "large" },
  { label: "Custom", value: "custom" },
];

export default function InputScreen({ zipTduMap, onSubmit }: Props) {
  const [zip, setZip] = useState("");
  const [profile, setProfile] = useState<UsageProfile>("medium");
  const [customKwh, setCustomKwh] = useState(9000);

  const tdu = zipTduMap[zip] ?? null;
  const zipError = zip.length === 5 && !tdu ? "ZIP code not found in deregulated area" : null;

  function handleSubmit() {
    if (!tdu) return;
    const annual_kwh = profile === "custom" ? customKwh : USAGE_KWH[profile];
    onSubmit({ zip, tdu, annual_kwh });
  }

  return (
    <div style={{ maxWidth: 480, margin: "0 auto", padding: 24 }}>
      <h1 style={{ fontSize: 22, fontWeight: 700, marginBottom: 24 }}>
        Texas Energy Price Optimizer
      </h1>

      <label style={{ display: "block", marginBottom: 16 }}>
        <div style={{ fontWeight: 600, marginBottom: 6 }}>ZIP Code</div>
        <input
          placeholder="ZIP code"
          value={zip}
          maxLength={5}
          onChange={(e) => setZip(e.target.value.replace(/\D/g, ""))}
          style={{ width: "100%", padding: "8px 12px", borderRadius: 6, border: "1px solid #cbd5e1", fontSize: 15 }}
        />
        {tdu && (
          <div style={{ marginTop: 6, fontSize: 13, color: "#16a34a" }}>
            ✓ {tdu} service area
          </div>
        )}
        {zipError && (
          <div style={{ marginTop: 6, fontSize: 13, color: "#dc2626" }}>{zipError}</div>
        )}
      </label>

      <div style={{ fontWeight: 600, marginBottom: 8 }}>Usage Profile</div>
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 16 }}>
        {PROFILES.map(({ label, value }) => (
          <button
            key={value}
            onClick={() => setProfile(value)}
            style={{
              padding: "8px 14px",
              borderRadius: 6,
              border: profile === value ? "2px solid #2563eb" : "1px solid #cbd5e1",
              background: profile === value ? "#eff6ff" : "#fff",
              fontWeight: profile === value ? 600 : 400,
              cursor: "pointer",
              fontSize: 13,
            }}
          >
            {label}
            {value !== "custom" && (
              <span style={{ opacity: 0.6, fontSize: 11, display: "block" }}>
                {(USAGE_KWH[value] / 1000).toFixed(0)}k kWh/yr
              </span>
            )}
          </button>
        ))}
      </div>

      {profile === "custom" && (
        <label style={{ display: "block", marginBottom: 16 }}>
          <div style={{ fontWeight: 600, marginBottom: 6 }}>Annual Usage (kWh)</div>
          <input
            type="number"
            value={customKwh}
            min={1000}
            max={50000}
            onChange={(e) => setCustomKwh(Number(e.target.value))}
            style={{ width: "100%", padding: "8px 12px", borderRadius: 6, border: "1px solid #cbd5e1", fontSize: 15 }}
          />
        </label>
      )}

      <button
        onClick={handleSubmit}
        disabled={!tdu}
        style={{
          width: "100%",
          padding: "12px",
          background: tdu ? "#2563eb" : "#94a3b8",
          color: "#fff",
          border: "none",
          borderRadius: 6,
          fontSize: 15,
          fontWeight: 600,
          cursor: tdu ? "pointer" : "not-allowed",
        }}
      >
        Compare Plans →
      </button>
    </div>
  );
}
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
npx vitest run src/components/InputScreen.test.tsx
```

Expected: 6 passed.

- [ ] **Step 5: Commit**

```bash
git add src/components/InputScreen.tsx src/components/InputScreen.test.tsx
git commit -m "feat: InputScreen — zip lookup, usage profile, submit"
```

---

### Task 14: ResultsScreen Component

**Files:**
- Create: `src/components/ResultsScreen.tsx`
- Create: `src/components/ResultsScreen.test.tsx`

- [ ] **Step 1: Write the failing tests**

Create `src/components/ResultsScreen.test.tsx`:

```tsx
import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import ResultsScreen from "./ResultsScreen";
import type { Plan, TduRates, Seasonality } from "../lib/types";

const TDU_RATES: TduRates = {
  Oncor: { customer_charge: 3.42, delivery_rate_per_kwh: 0.0386 },
  CenterPoint: { customer_charge: 4.39, delivery_rate_per_kwh: 0.0374 },
  TNMP: { customer_charge: 2.19, delivery_rate_per_kwh: 0.0441 },
  "AEP Central": { customer_charge: 3.14, delivery_rate_per_kwh: 0.0352 },
  "AEP North": { customer_charge: 3.14, delivery_rate_per_kwh: 0.0361 },
};

const SEASONALITY: Seasonality = { all: Array(12).fill(1.0) };

function makePlan(id: string, rate: number, tdu: Plan["tdu"] = "Oncor", renewable = 100, etf = 0, months = 12): Plan {
  return {
    plan_id: id,
    provider_name: "Provider",
    plan_name: `Plan ${id}`,
    tdu,
    term_months: months,
    cancellation_fee: etf,
    renewable_pct: renewable,
    enroll_url: `https://example.com/${id}`,
    facts_url: `https://example.com/facts/${id}`,
    parse_status: "verified",
    pricing_hash: id,
    pricing: { base_charge: 0, energy_rate_per_kwh: rate, min_usage_fee: null, bill_credits: [], tiered_rates: [] },
    csv_fallback: { avg_500_kwh: null, avg_1000_kwh: null, avg_2000_kwh: null },
  };
}

const PLANS: Plan[] = [
  makePlan("A", 0.12, "Oncor", 100, 0, 12),
  makePlan("B", 0.09, "Oncor", 15, 200, 12),  // cheapest
  makePlan("C", 0.11, "Oncor", 100, 0, 24),
];

describe("ResultsScreen", () => {
  it("renders plans sorted cheapest first", () => {
    render(
      <ResultsScreen
        plans={PLANS}
        tdu="Oncor"
        annualKwh={9000}
        tduRates={TDU_RATES}
        seasonality={SEASONALITY}
        onEdit={vi.fn()}
      />
    );
    const cards = screen.getAllByText(/Plan [ABC]/);
    expect(cards[0].textContent).toContain("B"); // cheapest first
  });

  it("filters by 100% renewable when selected", () => {
    render(
      <ResultsScreen
        plans={PLANS}
        tdu="Oncor"
        annualKwh={9000}
        tduRates={TDU_RATES}
        seasonality={SEASONALITY}
        onEdit={vi.fn()}
      />
    );
    fireEvent.click(screen.getByRole("button", { name: /renewable: any/i }));
    fireEvent.click(screen.getByText(/100% only/i));
    expect(screen.queryByText("Plan B")).not.toBeInTheDocument();
    expect(screen.getByText("Plan A")).toBeInTheDocument();
  });

  it("shows plan count", () => {
    render(
      <ResultsScreen
        plans={PLANS}
        tdu="Oncor"
        annualKwh={9000}
        tduRates={TDU_RATES}
        seasonality={SEASONALITY}
        onEdit={vi.fn()}
      />
    );
    expect(screen.getByText(/3 plans/i)).toBeInTheDocument();
  });

  it("calls onEdit when Edit button clicked", () => {
    const onEdit = vi.fn();
    render(
      <ResultsScreen
        plans={PLANS}
        tdu="Oncor"
        annualKwh={9000}
        tduRates={TDU_RATES}
        seasonality={SEASONALITY}
        onEdit={onEdit}
      />
    );
    fireEvent.click(screen.getByRole("button", { name: /edit/i }));
    expect(onEdit).toHaveBeenCalled();
  });

  it("filters by contract length", () => {
    render(
      <ResultsScreen
        plans={PLANS}
        tdu="Oncor"
        annualKwh={9000}
        tduRates={TDU_RATES}
        seasonality={SEASONALITY}
        onEdit={vi.fn()}
      />
    );
    fireEvent.click(screen.getByRole("button", { name: /contract: any/i }));
    fireEvent.click(screen.getByText(/1 year/i));
    expect(screen.queryByText("Plan C")).not.toBeInTheDocument(); // 24 months excluded
  });
});
```

- [ ] **Step 2: Run tests — verify they fail**

```bash
npx vitest run src/components/ResultsScreen.test.tsx
```

Expected: `Cannot find module './ResultsScreen'`

- [ ] **Step 3: Create `src/components/ResultsScreen.tsx`**

```tsx
import { useState, useMemo } from "react";
import type { Plan, TduName, TduRates, Seasonality, Filters } from "../lib/types";
import { calculateAnnualBill, estimateFromFallback } from "../lib/calculator";
import PlanCard from "./PlanCard";

interface Props {
  plans: Plan[];
  tdu: TduName;
  annualKwh: number;
  tduRates: TduRates;
  seasonality: Seasonality;
  onEdit: () => void;
}

const CONTRACT_OPTIONS = [
  { label: "Any", value: null },
  { label: "1 year", value: 12 },
  { label: "2 year", value: 24 },
  { label: "Month-to-month", value: 1 },
];

const RENEWABLE_OPTIONS = [
  { label: "Any", min: null, only100: false },
  { label: "100% only", min: null, only100: true },
  { label: "50%+", min: 50, only100: false },
];

const ETF_OPTIONS = [
  { label: "Any", max: null },
  { label: "$0 only", max: 0 },
  { label: "Under $100", max: 99 },
];

export default function ResultsScreen({ plans, tdu, annualKwh, tduRates, seasonality, onEdit }: Props) {
  const [contractFilter, setContractFilter] = useState<number | null>(null);
  const [renewableFilter, setRenewableFilter] = useState(0); // index into RENEWABLE_OPTIONS
  const [etfFilter, setEtfFilter] = useState(0); // index into ETF_OPTIONS

  const [openFilter, setOpenFilter] = useState<string | null>(null);

  const rankedPlans = useMemo(() => {
    const tduPlans = plans.filter((p) => p.tdu === tdu);

    const withCosts = tduPlans.map((plan) => {
      const result =
        plan.parse_status === "verified" && plan.pricing
          ? calculateAnnualBill(annualKwh, plan, tduRates, seasonality)
          : estimateFromFallback(annualKwh, plan);
      return { plan, result };
    });

    return withCosts.sort((a, b) => a.result.total - b.result.total);
  }, [plans, tdu, annualKwh, tduRates, seasonality]);

  const filtered = useMemo(() => {
    return rankedPlans.filter(({ plan }) => {
      if (contractFilter !== null && plan.term_months !== contractFilter) return false;
      const rOpt = RENEWABLE_OPTIONS[renewableFilter];
      if (rOpt.only100 && plan.renewable_pct !== 100) return false;
      if (rOpt.min !== null && (plan.renewable_pct ?? 0) < rOpt.min) return false;
      const eOpt = ETF_OPTIONS[etfFilter];
      if (eOpt.max !== null && (plan.cancellation_fee ?? 0) > eOpt.max) return false;
      return true;
    });
  }, [rankedPlans, contractFilter, renewableFilter, etfFilter]);

  function FilterButton({ label, isOpen, onClick }: { label: string; isOpen: boolean; onClick: () => void }) {
    return (
      <button
        onClick={onClick}
        style={{
          padding: "3px 10px",
          fontSize: 12,
          borderRadius: 4,
          border: "1px solid #cbd5e1",
          background: isOpen ? "#eff6ff" : "#fff",
          cursor: "pointer",
        }}
      >
        {label}
      </button>
    );
  }

  return (
    <div style={{ maxWidth: 720, margin: "0 auto", padding: "0 0 32px" }}>
      {/* Top bar */}
      <div
        style={{
          background: "#f8fafc",
          borderBottom: "1px solid #e2e8f0",
          padding: "12px 16px",
          display: "flex",
          gap: 12,
          alignItems: "center",
          flexWrap: "wrap",
        }}
      >
        <span style={{ fontSize: 13, fontWeight: 500 }}>
          {tdu} · {(annualKwh / 1000).toFixed(0)}k kWh/yr
        </span>
        <button
          onClick={onEdit}
          style={{ fontSize: 12, padding: "4px 10px", borderRadius: 4, border: "1px solid #cbd5e1", background: "#fff", cursor: "pointer" }}
        >
          Edit
        </button>
        <div style={{ marginLeft: "auto", display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
          <span style={{ fontSize: 12, opacity: 0.6 }}>Filters:</span>

          <div style={{ position: "relative" }}>
            <FilterButton
              label={`Contract: ${contractFilter ? contractFilter + " mo" : "Any"}`}
              isOpen={openFilter === "contract"}
              onClick={() => setOpenFilter(openFilter === "contract" ? null : "contract")}
            />
            {openFilter === "contract" && (
              <div style={{ position: "absolute", top: "100%", left: 0, background: "#fff", border: "1px solid #e2e8f0", borderRadius: 6, zIndex: 10, padding: 4, minWidth: 120 }}>
                {CONTRACT_OPTIONS.map((o) => (
                  <div
                    key={String(o.value)}
                    onClick={() => { setContractFilter(o.value); setOpenFilter(null); }}
                    style={{ padding: "6px 10px", cursor: "pointer", fontSize: 13, background: contractFilter === o.value ? "#eff6ff" : "transparent" }}
                  >
                    {o.label}
                  </div>
                ))}
              </div>
            )}
          </div>

          <div style={{ position: "relative" }}>
            <FilterButton
              label={`Renewable: ${RENEWABLE_OPTIONS[renewableFilter].label}`}
              isOpen={openFilter === "renewable"}
              onClick={() => setOpenFilter(openFilter === "renewable" ? null : "renewable")}
            />
            {openFilter === "renewable" && (
              <div style={{ position: "absolute", top: "100%", left: 0, background: "#fff", border: "1px solid #e2e8f0", borderRadius: 6, zIndex: 10, padding: 4, minWidth: 120 }}>
                {RENEWABLE_OPTIONS.map((o, i) => (
                  <div
                    key={o.label}
                    onClick={() => { setRenewableFilter(i); setOpenFilter(null); }}
                    style={{ padding: "6px 10px", cursor: "pointer", fontSize: 13, background: renewableFilter === i ? "#eff6ff" : "transparent" }}
                  >
                    {o.label}
                  </div>
                ))}
              </div>
            )}
          </div>

          <div style={{ position: "relative" }}>
            <FilterButton
              label={`ETF: ${ETF_OPTIONS[etfFilter].label}`}
              isOpen={openFilter === "etf"}
              onClick={() => setOpenFilter(openFilter === "etf" ? null : "etf")}
            />
            {openFilter === "etf" && (
              <div style={{ position: "absolute", top: "100%", left: 0, background: "#fff", border: "1px solid #e2e8f0", borderRadius: 6, zIndex: 10, padding: 4, minWidth: 120 }}>
                {ETF_OPTIONS.map((o, i) => (
                  <div
                    key={o.label}
                    onClick={() => { setEtfFilter(i); setOpenFilter(null); }}
                    style={{ padding: "6px 10px", cursor: "pointer", fontSize: 13, background: etfFilter === i ? "#eff6ff" : "transparent" }}
                  >
                    {o.label}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Plan count */}
      <div style={{ padding: "10px 16px", fontSize: 13, opacity: 0.6 }}>
        {filtered.length} plans found
      </div>

      {/* Plan list */}
      <div style={{ padding: "0 16px", display: "flex", flexDirection: "column", gap: 10 }}>
        {filtered.map(({ plan, result }, i) => (
          <PlanCard key={plan.plan_id} rank={i + 1} plan={plan} result={result} />
        ))}
        {filtered.length === 0 && (
          <div style={{ textAlign: "center", padding: 32, opacity: 0.5 }}>
            No plans match the current filters.
          </div>
        )}
      </div>

      <div style={{ padding: "12px 16px", fontSize: 11, opacity: 0.5, textAlign: "center" }}>
        Costs include TDU delivery charges. Ranked by 12-month true cost. Data updated daily.
      </div>
    </div>
  );
}
```

- [ ] **Step 4: Run tests — verify they pass**

```bash
npx vitest run src/components/ResultsScreen.test.tsx
```

Expected: 5 passed.

- [ ] **Step 5: Commit**

```bash
git add src/components/ResultsScreen.tsx src/components/ResultsScreen.test.tsx
git commit -m "feat: ResultsScreen — ranked plans with contract/renewable/ETF filters"
```

---

### Task 15: App.tsx Wiring

**Files:**
- Modify: `src/App.tsx`
- Modify: `src/index.css`

- [ ] **Step 1: Replace `src/App.tsx`**

```tsx
import { useState, useEffect } from "react";
import type { PlansData, TduRates, Seasonality, TduName } from "./lib/types";
import InputScreen from "./components/InputScreen";
import ResultsScreen from "./components/ResultsScreen";

interface SearchState {
  zip: string;
  tdu: TduName;
  annual_kwh: number;
}

export default function App() {
  const [plansData, setPlansData] = useState<PlansData | null>(null);
  const [tduRates, setTduRates] = useState<TduRates | null>(null);
  const [seasonality, setSeasonality] = useState<Seasonality | null>(null);
  const [zipTduMap, setZipTduMap] = useState<Record<string, TduName>>({});
  const [search, setSearch] = useState<SearchState | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      fetch("/data/plans.json").then((r) => r.json()),
      fetch("/data/tdu-rates.json").then((r) => r.json()),
      fetch("/data/seasonality.json").then((r) => r.json()),
      fetch("/data/zip-tdu-map.json").then((r) => r.json()),
    ])
      .then(([plans, rates, season, zipMap]) => {
        setPlansData(plans);
        setTduRates(rates);
        setSeasonality(season);
        setZipTduMap(zipMap);
      })
      .catch(() => setError("Failed to load plan data. Please try again later."));
  }, []);

  if (error) {
    return (
      <div style={{ padding: 32, textAlign: "center", color: "#dc2626" }}>{error}</div>
    );
  }

  if (!plansData || !tduRates || !seasonality) {
    return (
      <div style={{ padding: 32, textAlign: "center", opacity: 0.5 }}>Loading plans…</div>
    );
  }

  if (!search) {
    return <InputScreen zipTduMap={zipTduMap} onSubmit={setSearch} />;
  }

  return (
    <ResultsScreen
      plans={plansData.plans}
      tdu={search.tdu}
      annualKwh={search.annual_kwh}
      tduRates={tduRates}
      seasonality={seasonality}
      onEdit={() => setSearch(null)}
    />
  );
}
```

- [ ] **Step 2: Replace `src/index.css`**

```css
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #f8fafc; color: #1e293b; }
```

- [ ] **Step 3: Start dev server and verify**

```bash
npm run dev
```

Open `http://localhost:5173` in a browser.

Verify:
- Input screen loads with ZIP field and profile buttons
- Entering `77002` shows "CenterPoint service area"
- Selecting a profile and clicking "Compare Plans" shows results screen
- Results are sorted cheapest first
- Filter dropdowns work
- "Edit" button returns to input screen
- Plans with `pending_review` show the estimate badge

- [ ] **Step 4: Commit**

```bash
git add src/App.tsx src/index.css
git commit -m "feat: App.tsx — wire InputScreen and ResultsScreen with data loading"
```

---

### Task 16: EFL Stub

**Files:**
- Create: `api/parse_efl.py`
- Create: `src/components/EflUpload.tsx`

- [ ] **Step 1: Create `api/parse_efl.py`**

```python
from http.server import BaseHTTPRequestHandler
import json


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        self.send_response(501)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(
            json.dumps({"error": "EFL upload not yet implemented"}).encode()
        )
```

- [ ] **Step 2: Create `src/components/EflUpload.tsx`**

```tsx
export default function EflUpload() {
  return (
    <div
      style={{
        border: "1px dashed #cbd5e1",
        borderRadius: 8,
        padding: "16px 20px",
        textAlign: "center",
        opacity: 0.5,
        cursor: "not-allowed",
        userSelect: "none",
      }}
    >
      <div style={{ fontSize: 13, fontWeight: 600 }}>Upload Renewal Offer (EFL)</div>
      <div style={{ fontSize: 12, marginTop: 4 }}>Coming soon — compare your renewal offer against live plans</div>
    </div>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add api/parse_efl.py src/components/EflUpload.tsx
git commit -m "feat: EFL stub — api/parse_efl.py 501 placeholder and disabled UI"
```

---

### Task 17: Vercel Deployment

**Files:**
- Create: `vercel.json`

- [ ] **Step 1: Create `vercel.json`**

```json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "framework": "vite"
}
```

- [ ] **Step 2: Push to GitHub**

```bash
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

- [ ] **Step 3: Connect to Vercel**

1. Go to `vercel.com` → New Project → Import from GitHub
2. Select your repo
3. Vercel auto-detects Vite — click Deploy
4. In Vercel project Settings → Environment Variables, add:
   - `ANTHROPIC_API_KEY`
   - `EIA_API_KEY`

- [ ] **Step 4: Verify deployment**

After deploy completes, open the Vercel URL and verify:
- Plans load correctly
- ZIP lookup works
- Filters work
- No console errors

- [ ] **Step 5: Trigger initial pipeline run**

In GitHub: Actions tab → Update Plans → Run workflow (manual dispatch).

Wait ~2 minutes, then verify `public/data/plans.json` in the repo has been updated and Vercel has re-deployed.

- [ ] **Step 6: Final commit**

```bash
git add vercel.json
git commit -m "feat: vercel config"
git push
```

---

## Summary

| Phase | Tasks | Tests |
|---|---|---|
| Pipeline | 1–9 | 39 pytest tests |
| Frontend | 10–17 | 28 vitest tests |

**Checkpoint between phases:** After Task 9, `public/data/plans.json` exists locally. Verify it has the correct schema before starting Task 10.
