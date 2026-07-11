import hashlib
import io
import json
import os
import re
from pathlib import Path

import httpx
import pypdf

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
    "ONCOR ELECTRIC DELIVERY COMPANY": "Oncor",
    "CENTERPOINT": "CenterPoint",
    "CENTERPOINT ENERGY HOUSTON ELECTRIC LLC": "CenterPoint",
    "AEP CENTRAL": "AEP Central",
    "AEP TEXAS CENTRAL": "AEP Central",
    "AEP NORTH": "AEP North",
    "AEP TEXAS NORTH": "AEP North",
    "TNMP": "TNMP",
    "TEXAS-NEW MEXICO POWER COMPANY": "TNMP",
    "LUBBOCK POWER & LIGHT SYSTEM": "Lubbock Power & Light",
}


def compute_hash(fees_credits: str, special_terms: str, pdf_text: str = "") -> str:
    text = (fees_credits or "") + "|" + (special_terms or "") + "|" + (pdf_text or "")
    return hashlib.sha256(text.encode()).hexdigest()


def normalize_tdu(utility_code: str) -> str:
    return TDU_CODE_MAP.get(utility_code.upper().strip(), utility_code.strip())


def fetch_pdf_text(url: str) -> str:
    if not url:
        return ""
    try:
        response = httpx.get(url, timeout=30, follow_redirects=True)
        response.raise_for_status()
        reader = pypdf.PdfReader(io.BytesIO(response.content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        return ""


def build_pricing_prompt(pdf_text: str, fees_credits: str, special_terms: str) -> str:
    parts = []
    if pdf_text:
        parts.append(f"EFL Document:\n{pdf_text}")
    if fees_credits:
        parts.append(f"Fees/Credits (from PUCT): {fees_credits}")
    if special_terms:
        parts.append(f"Special Terms (from PUCT): {special_terms}")
    return "\n\n".join(parts)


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


def _parse_float(val):
    try:
        return float(str(val).replace("$", "").replace(",", "").strip())
    except (ValueError, TypeError, AttributeError):
        return None


def _parse_int(val):
    try:
        return int(str(val).strip())
    except (ValueError, TypeError, AttributeError):
        return None


def _parse_renewable(val: str):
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
    total = len(raw_plans)

    for i, row in enumerate(raw_plans, 1):
        plan_id = row.get("idKey", "").strip()
        fees = row.get("Fees/Credits", "") or ""
        terms = row.get("SpecialTerms", "") or ""
        facts_url = row.get("FactsURL", "").strip()

        pdf_text = fetch_pdf_text(facts_url)
        pricing_hash = compute_hash(fees, terms, pdf_text)

        if plan_id in prev_by_id and prev_by_id[plan_id].get("pricing_hash") == pricing_hash:
            results.append(prev_by_id[plan_id])
            skipped += 1
            continue

        user_text = build_pricing_prompt(pdf_text, fees, terms)
        pricing, parse_status = parse_pricing(user_text, client, model, provider)
        parsed += 1

        if i % 50 == 0:
            print(f"  {i}/{total} plans processed ({skipped} skipped, {parsed} parsed)...")

        results.append({
            "plan_id": plan_id,
            "provider_name": row.get("RepCompany", "").strip(),
            "plan_name": row.get("Product", "").strip(),
            "tdu": normalize_tdu(row.get("TduCompanyName", "")),
            "term_months": _parse_int(row.get("TermValue")),
            "cancellation_fee": _parse_float(row.get("CancelFee")),
            "renewable_pct": _parse_int(row.get("Renewable")),
            "enroll_url": row.get("EnrollURL", "").strip(),
            "facts_url": facts_url,
            "parse_status": parse_status,
            "pricing_hash": pricing_hash,
            "pricing": pricing,
            "csv_fallback": {
                "avg_500_kwh": _parse_float(row.get("kwh500")),
                "avg_1000_kwh": _parse_float(row.get("kwh1000")),
                "avg_2000_kwh": _parse_float(row.get("kwh2000")),
            },
        })

    with open(prev_parsed_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
    print(f"Parsed {parsed} plans, skipped {skipped} unchanged, total {len(results)}")


if __name__ == "__main__":
    main()
