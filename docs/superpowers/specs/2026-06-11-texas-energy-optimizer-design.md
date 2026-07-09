# Texas Energy Price Optimizer — MVP Design Spec

**Date:** 2026-06-11  
**Status:** Draft  
**Scope:** MVP — static site with daily-updated plan data, client-side billing math, and LLM-assisted pricing parser

---

## 1. Problem Statement

Texas deregulated electricity customers can choose from 200–400+ competing retail plans, but accurate cost comparison is hard. Power to Choose (PUCT's official marketplace) shows advertised rates, but the actual bill depends on usage-tiered pricing, base charges, bill credits, and TDU delivery fees that vary by ZIP code. This tool computes the true 12-month cost for each plan given a user's actual usage profile.

---

## 2. Scope

### In Scope (MVP)

- Ingest fixed-rate, non-prepaid plans from Power to Choose CSV
- Parse complex free-text pricing fields into a structured JSON schema via LLM
- Calculate true monthly and annual bill estimates including TDU delivery charges
- Apply seasonality curves derived from EIA consumption data
- Present ranked results with filters for contract length, renewable %, and ETF
- Surface `pending_review` plans with an "estimated pricing" badge
- Admin correction workflow via `data/manual-corrections.json`
- Daily automated refresh via GitHub Actions cron
- Static site deployable to Vercel or Netlify

### Out of Scope (future spec)

- EFL PDF upload for comparing renewal offers (deferred — requires serverless function)
- Provider ratings / reputation scores (Phase 2)
- Variable-rate or prepaid plan types

---

## 3. Architecture Overview

```
GITHUB ACTIONS (cron: 0 6 * * * + push: manual-corrections.json)
  │
  ├─ 1. scripts/ingest.py              — Download CSV from PUCT
  ├─ 2. scripts/parse.py               — LLM: pricing text → JSON schema (hash-diffed)
  ├─ 3. scripts/derive_seasonality.py  — Fetch EIA consumption data → monthly curves
  └─ 4. scripts/build_plans.py         — Merge corrections, write public/data/plans.json

public/data/plans.json  ←committed to repo→  Vercel auto-deploy
                                                    │
                                            React static site
                                        (client-side math engine)
```

The pipeline runs entirely in GitHub Actions, commits the output JSON, and Vercel rebuilds on every commit to `main`. There is no server at runtime — the frontend is a fully static site.

---

## 4. Data Sources

| Source | Data | Update Frequency |
|---|---|---|
| `powertochoose.org/en-us/Plan/ExportToCsv` | All plan listings | Daily pull |
| PUCT-approved tariff schedules | TDU delivery rates (static) | Update manually on rate changes |
| EIA Electric Power Monthly API | Texas statewide monthly residential sales | Annual re-derive |
| `data/manual-corrections.json` | Admin overrides for `pending_review` plans | Push-triggered |

---

## 5. Pipeline Scripts

### 5.1 `scripts/ingest.py`

Downloads the Power to Choose CSV and writes it to `data/raw/plans.csv`.

Filters to:
- `[PlanType]` = `"Fixed Rate"`
- `[Prepaid]` = `"No"`

Outputs an array of raw plan objects keyed by `[IDFROM]` (plan ID).

Dependencies: `httpx`, `csv` (stdlib)

### 5.2 `scripts/parse.py`

Converts free-text pricing fields into the structured `pricing` schema (§6.1).

**Fields parsed by LLM:**

| CSV Field | Content Type | Example |
|---|---|---|
| `[Fees/Credits]` | Mixed text + numeric | "Bill credit of $50 for usage 1000–2000 kWh/mo; $15 fee if under 1000 kWh" |
| `[SpecialTerms]` | Free-form text | "Rate changes to 8.5¢ after 24 months; cancellation fee $175" |

**Fields read directly from CSV (no LLM needed):**

`[TermValue]` (contract months), `[TerminationFee]` (ETF dollars), `[RenewableEnergyDesc]` (renewable %), `[enroll_phone]` / `[enroll_url]`, `[facts_url]`, `[UtilityCode]` (TDU).

**Hash-diffing:** Before calling the LLM, compute a SHA-256 hash of the concatenated `[Fees/Credits]` + `[SpecialTerms]` fields. If the hash matches the stored `pricing_hash` from the previous run, skip the LLM call entirely and carry forward the existing parsed result.

**Provider abstraction:**

```python
# LLM_PROVIDER env var: 'anthropic' (default) | 'lm_studio'
import os
provider = os.getenv("LLM_PROVIDER", "anthropic")

if provider == "lm_studio":
    from openai import OpenAI
    llm = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")
    model = os.getenv("LM_STUDIO_MODEL", "local-model")
else:
    import anthropic
    llm = anthropic.Anthropic()
    model = "claude-haiku-4-5"
```

Use `LLM_PROVIDER=lm_studio` locally for free development iteration. GitHub Actions always uses the Anthropic API via `ANTHROPIC_API_KEY` in repo secrets.

**Parse status:**

- `verified` — LLM returned a valid JSON result that passes schema validation
- `pending_review` — LLM call failed, returned invalid JSON, or confidence is low; fall back to `csv_fallback` averages

**System prompt (abbreviated):**

```
You are a pricing parser for Texas electricity plans. Extract the structured pricing 
details from the free-text fields below and return ONLY valid JSON matching the schema.
If you cannot parse a field with confidence, set it to null rather than guessing.
```

Dependencies: `anthropic`, `openai` (for LM Studio fallback), `hashlib` (stdlib), `json` (stdlib)

### 5.3 `scripts/derive_seasonality.py`

Fetches Texas statewide monthly residential electricity sales from the EIA Electric Power Monthly API and derives a 12-month relative consumption curve. A single statewide curve is used for all TDUs — per-zone variance is small enough for MVP purposes.

**Data source:** EIA Open Data API v2 — Retail Sales endpoint

```
GET https://api.eia.gov/v2/electricity/retail-sales/data/
  ?frequency=monthly
  &data[0]=sales
  &facets[stateid][]=TX
  &facets[sectorName][]=residential
  &sort[0][column]=period
  &sort[0][direction]=desc
  &length=24
  &api_key=<EIA_API_KEY>
```

A free EIA API key is available at `eia.gov/opendata/register.php`. Store it as `EIA_API_KEY` in GitHub repo secrets and in `.env.local` for local runs.

**Algorithm:**

1. Fetch the most recent 24 months of data
2. Take the most recent complete 12-month window (drop the current partial month)
3. Divide each month's sales by the 12-month total, then multiply by 12 to produce relative multipliers that sum to 12

```python
multipliers = [(m["sales"] / annual_total) * 12 for m in last_12]
```

**Output:** `public/data/seasonality.json`

```json
{
  "all": [0.85, 0.82, 0.88, 0.92, 1.08, 1.25, 1.45, 1.42, 1.20, 0.98, 0.88, 0.86]
}
```

The array is indexed Jan–Dec. All TDUs read from `seasonality["all"]`.

**Update cadence:** Rerun annually (or on demand via `workflow_dispatch`). Monthly variation in the curve is minimal year-to-year; annual re-derive keeps it accurate without adding pipeline complexity.

Dependencies: `httpx`, `json` (stdlib)

**Phase 2 improvement:** Replace the single statewide curve with per-zone curves derived from ERCOT historical load data (`ercot.com/gridinfo/load/load_hist`). ERCOT weather zones map closely to TDU territories (North ≈ Oncor, Houston ≈ CenterPoint, South ≈ AEP Central/TNMP, West ≈ AEP North/TNMP), giving more accurate seasonal estimates per region. The `seasonality.json` schema already supports this — add keys per TDU and update the lookup in `calculate_annual_bill`.

### 5.4 `scripts/build_plans.py`

1. Load `data/raw/plans-parsed.json` (output of `parse.py`)
2. Apply overrides from `data/manual-corrections.json`
3. Promote corrected plans from `pending_review` to `verified`
4. Write `public/data/plans.json` with `generated_at` timestamp
5. Write `public/data/zip-tdu-map.json` (ZIP → TDU lookup)

Dependencies: `json` (stdlib), `datetime` (stdlib)

---

## 6. Data Schemas

### 6.1 `public/data/plans.json`

```json
{
  "generated_at": "2026-06-11T06:00:00Z",
  "plans": [
    {
      "plan_id": "string",
      "provider_name": "string",
      "plan_name": "string",
      "tdu": "Oncor | CenterPoint | TNMP | AEP Central | AEP North",
      "term_months": 12,
      "cancellation_fee": 175.00,
      "renewable_pct": 100,
      "enroll_url": "string",
      "facts_url": "string",
      "parse_status": "verified | pending_review",
      "pricing_hash": "sha256-abc123",
      "pricing": {
        "base_charge": 9.95,
        "energy_rate_per_kwh": 0.085,
        "min_usage_fee": {
          "applies_under_kwh": 1000,
          "fee_amount": 15.00
        },
        "bill_credits": [
          { "min_kwh": 1000, "max_kwh": 2000, "credit_amount": 50.00 }
        ],
        "tiered_rates": [
          { "min_kwh": 2001, "max_kwh": null, "rate_per_kwh": 0.045 }
        ]
      },
      "csv_fallback": {
        "avg_500_kwh": 68.50,
        "avg_1000_kwh": 112.00,
        "avg_2000_kwh": 189.00
      }
    }
  ]
}
```

All `pricing` sub-fields are nullable. If `parse_status` is `pending_review`, the frontend uses `csv_fallback` averages for display and shows the estimate badge.

### 6.2 `public/data/tdu-rates.json` (static)

```json
{
  "Oncor":       { "customer_charge": 3.42, "delivery_rate_per_kwh": 0.0386 },
  "CenterPoint": { "customer_charge": 4.39, "delivery_rate_per_kwh": 0.0374 },
  "TNMP":        { "customer_charge": 2.19, "delivery_rate_per_kwh": 0.0441 },
  "AEP Central": { "customer_charge": 3.14, "delivery_rate_per_kwh": 0.0352 },
  "AEP North":   { "customer_charge": 3.14, "delivery_rate_per_kwh": 0.0361 }
}
```

Source: PUCT-approved tariff schedules. Update manually when TDU rates change (typically annually).

### 6.3 `data/manual-corrections.json`

```json
{
  "corrections": [
    {
      "plan_id": "string",
      "corrected_by": "admin",
      "corrected_at": "2026-06-11T14:23:00Z",
      "pricing": {
        "base_charge": 9.95,
        "energy_rate_per_kwh": 0.079,
        "min_usage_fee": null,
        "bill_credits": [],
        "tiered_rates": []
      }
    }
  ]
}
```

Pushing a change to this file triggers the GitHub Actions workflow immediately, rebuilding `plans.json` and deploying within ~2 minutes.

---

## 7. Math Engine

### 7.1 Billing Formula

```python
# scripts/calculator.py
def calculate_bill(usage_kwh: float, plan: dict, tdu_rates: dict) -> float:
    pricing = plan["pricing"]
    tdu = tdu_rates[plan["tdu"]]

    # Base energy charge
    bill = pricing["base_charge"] + (usage_kwh * pricing["energy_rate_per_kwh"])

    # Tiered rate adjustments (add delta above base rate for qualifying tiers)
    for tier in pricing.get("tiered_rates") or []:
        if usage_kwh > tier["min_kwh"]:
            tier_kwh = (
                min(usage_kwh, tier["max_kwh"]) - tier["min_kwh"]
                if tier["max_kwh"] is not None
                else usage_kwh - tier["min_kwh"]
            )
            bill += tier_kwh * (tier["rate_per_kwh"] - pricing["energy_rate_per_kwh"])

    # Minimum usage fee
    muf = pricing.get("min_usage_fee")
    if muf and usage_kwh < muf["applies_under_kwh"]:
        bill += muf["fee_amount"]

    # Bill credits
    for credit in pricing.get("bill_credits") or []:
        if usage_kwh >= credit["min_kwh"] and (
            credit["max_kwh"] is None or usage_kwh <= credit["max_kwh"]
        ):
            bill -= credit["credit_amount"]

    # TDU pass-through (always added)
    bill += tdu["customer_charge"] + (usage_kwh * tdu["delivery_rate_per_kwh"])

    return max(bill, 0.0)
```

### 7.2 Annual Estimate

Given a user's annual kWh total and TDU, distribute usage across 12 months using the seasonality curve, then sum monthly bills:

```python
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

### 7.3 Pending Review Fallback

If `plan["parse_status"] == "pending_review"`, skip the math engine and interpolate from `csv_fallback` averages using the user's estimated monthly usage. Mark the result with `~` prefix and show the estimate badge.

---

## 8. Frontend

### 8.1 Tech Stack

- React (Vite)
- TypeScript
- No backend — all computation runs client-side
- Deployed as static site on Vercel or Netlify

### 8.2 User Flow

1. **Input screen:** ZIP code → auto-resolve TDU → usage profile (quick profile selector or 12-month manual input)
2. **Results screen:** plans ranked by 12-month true cost, with filter bar
3. **Plan card:** provider, plan name, 12-mo total, avg/mo, renewable %, ETF, contract length, enroll CTA

### 8.3 Quick Profile Options

| Label | Annual kWh |
|---|---|
| Small apartment | 5,000 kWh |
| Medium home | 9,000 kWh |
| Large home | 14,400 kWh |
| Custom | manual 12-month input |

### 8.4 Filters

| Filter | Source field | Options |
|---|---|---|
| Contract length | `term_months` | Any / 1 year / 2 year / Month-to-month |
| Renewable % | `renewable_pct` | Any / 100% only / 50%+ |
| Early termination fee | `cancellation_fee` | Any / $0 only / Under $100 |

### 8.5 Plan Card States

**Verified plan:**
```
#1 Best  Reliant Basic Choice 12               [Enroll →]
         Reliant Energy · 12 months
         $1,842 / yr   $153 / mo   🌿 100%   ETF $150
```

**Pending review plan:**
```
#3       Gexa Energy Saver 12                  [Enroll →]
         Gexa Energy · 12 months
         ⚠ Estimated pricing — under review
         ~$1,920 / yr   ~$160 / mo   🌿 100%   ETF $0
```

Footer: *"Costs include TDU delivery charges. Ranked by 12-month true cost. Data updated daily."*

---

## 9. GitHub Actions Workflow

```yaml
# .github/workflows/update-plans.yml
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

      - run: pip install -r scripts/requirements.txt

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
          git add public/data/plans.json public/data/zip-tdu-map.json
          git diff --staged --quiet || git commit -m "chore: update plans data [skip ci]"
          git push
```

The `[skip ci]` tag prevents the commit from re-triggering the workflow. Vercel's git integration deploys automatically on every push to `main`.

---

## 10. LLM Cost Estimates

### Initial parse (one-time)

~300 plans × (800 input + 200 output tokens) using Claude Haiku 4.5:
- Input: 240K tokens × $1.00/MTok = **$0.24**
- Output: 60K tokens × $5.00/MTok = **$0.30**
- **Total: ~$0.54**

### Daily cron (ongoing)

With hash-diffing, only changed plans are re-parsed. Most days: 0–20 plans change.

| Day type | Plans re-parsed | Estimated cost |
|---|---|---|
| Quiet day | 0–5 | ~$0.00 |
| Typical day | 5–20 | ~$0.01–0.02 |
| Active day | 20–50 | ~$0.02–0.05 |
| Mass update day | 50–100 | ~$0.05–0.10 |

**Estimated monthly: $0–$2.** Worst-case month under $5.

### Local development

Set `LLM_PROVIDER=lm_studio` in `.env.local` to use a local model (Llama 3.1 8B or Mistral 7B) via LM Studio at `http://localhost:1234/v1`. Free, OpenAI-compatible API. Expect slightly more `pending_review` results locally — that's acceptable for development.

---

## 11. Admin Correction Workflow

1. Pipeline tags a plan as `pending_review` (LLM parse failed or low-confidence)
2. Admin opens `data/manual-corrections.json`, adds or edits the correction entry
3. Pushes to `main`
4. GitHub Actions push trigger fires, pipeline reruns, plan is promoted to `verified`
5. Vercel deploys the updated site — total turnaround ~2 minutes

---

## 12. Environment Variables

| Variable | Where set | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | GitHub repo secret | LLM calls in CI |
| `LLM_PROVIDER` | `.env.local` (local only) | `lm_studio` for free local dev |
| `LM_STUDIO_MODEL` | `.env.local` (optional) | Override local model name |
| `EIA_API_KEY` | GitHub repo secret + `.env.local` | EIA Open Data API for seasonality derive |

---

## 13. File Structure

```
/
├── api/
│   └── parse_efl.py              # Vercel serverless function (stub — Phase 2)
├── public/
│   └── data/
│       ├── plans.json            # generated by pipeline
│       ├── zip-tdu-map.json      # generated by pipeline
│       ├── tdu-rates.json        # static, update manually
│       └── seasonality.json      # generated by derive_seasonality.py
├── src/
│   ├── lib/
│   │   ├── calculator.ts         # billing math engine (TypeScript mirror of scripts/calculator.py)
│   │   └── types.ts              # Plan, TDURates, SeasonalityCurves
│   ├── components/
│   │   ├── InputScreen.tsx
│   │   ├── ResultsScreen.tsx
│   │   ├── PlanCard.tsx
│   │   └── EflUpload.tsx         # disabled upload UI — wired to /api/parse-efl (Phase 2)
│   └── App.tsx
├── scripts/
│   ├── ingest.py
│   ├── parse.py
│   ├── derive_seasonality.py
│   ├── build_plans.py
│   ├── calculator.py             # calculate_bill, calculate_annual_bill
│   └── requirements.txt          # anthropic, openai, httpx
├── data/
│   ├── raw/                      # gitignored CSV downloads
│   └── manual-corrections.json   # committed, push-triggered
└── .github/
    └── workflows/
        └── update-plans.yml
```

---

## 14. Serverless API Layer

Vercel detects the `api/` directory automatically and deploys each file as a serverless endpoint alongside the static site. No hosting model change is required — the main plan-comparison flow remains fully static.

### 14.1 `api/parse_efl.py` (stub)

Returns 501 in MVP. Reserving the endpoint now means Phase 2 is purely additive: implement the function body, unhide `EflUpload.tsx`, and deploy.

```python
# api/parse_efl.py
from http.server import BaseHTTPRequestHandler

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        self.send_response(501)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"error": "EFL upload not yet implemented"}')
```

### 14.2 Phase 2 implementation (separate spec)

When EFL upload is ready, `api/parse_efl.py` will:

1. Receive a multipart PDF upload from the browser
2. Extract text from the PDF (via `pdfplumber` or similar)
3. Call the LLM (same Haiku model, same `ANTHROPIC_API_KEY` secret) to parse pricing fields into the same `pricing` schema used by `plans.json`
4. Return the parsed plan object to the frontend for side-by-side comparison

No new infrastructure, secrets, or hosting changes needed — the `ANTHROPIC_API_KEY` already present in Vercel's environment variables (set when the pipeline was wired up) is available to the serverless function automatically.

### 14.3 Frontend wiring

`EflUpload.tsx` is included in the MVP build but rendered disabled with a "Coming soon" state. It is already wired to call `POST /api/parse-efl` so Phase 2 requires no frontend routing changes — only removing the disabled state and implementing the API handler.

---

## 15. Future Work (separate specs)

- **EFL PDF upload** — implement `api/parse_efl.py` body and enable `EflUpload.tsx`. Infrastructure is already in place via the `api/` stub (see §14).
- **Provider reputation scores** — PUC complaint ratios or curated ratings per REP.
- **Variable-rate plan support** — requires additional pricing schema fields.
