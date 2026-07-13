import hashlib
import json
import os
import re
from pathlib import Path
from typing import Optional

from docling.document_converter import DocumentConverter

RAW_DIR = Path("data/raw")

SYSTEM_PROMPT = (
    "You are a pricing parser for Texas electricity plans. Extract pricing details "
    "from the text below and return ONLY valid JSON with this exact structure:\n"
    '{"base_charge": <number or null>, "energy_rate_per_kwh": <number or null>, '
    '"min_usage_fee": {"applies_under_kwh": <number>, "fee_amount": <number>} or null, '
    '"bill_credits": [{"min_kwh": <number>, "max_kwh": <number or null>, "credit_amount": <number>}], '
    '"tiered_rates": [{"min_kwh": <number>, "max_kwh": <number or null>, "rate_per_kwh": <number>}]}\n'
    "IMPORTANT RULES:\n"
    "1. All rates (energy_rate_per_kwh, rate_per_kwh) must be in DOLLARS per kWh, not cents. "
    "EFLs often show rates in cents (e.g. '7.8872¢/kWh') — convert to dollars by dividing by 100 (e.g. 0.078872). "
    "base_charge and fee_amount are in dollars. credit_amount is in dollars.\n"
    "2. IGNORE the summary pricing table at the top of EFL documents that shows average total price "
    "at 500 kWh, 1000 kWh, and 2000 kWh usage. These are blended average prices, NOT tiered rates. "
    "Do NOT put these values in tiered_rates. They are the same as the kwh500/kwh1000/kwh2000 CSV columns.\n"
    "3. tiered_rates should only contain actual marginal rate schedule changes — e.g. a block rate "
    "where the per-kWh charge changes above a usage threshold. Leave tiered_rates as [] if no such "
    "structure exists in the pricing details section of the document.\n"
    "4. Return null for any field you cannot extract with confidence. "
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


_REAL_PRICING_START = re.compile(
    r"^(Base Charge|Energy Charge|The |This |Your )"
)

_NBSP = re.compile(r"\xa0")


def _normalize_spaces(text: str) -> str:
    return _NBSP.sub(" ", text)


def strip_efl_summary_table_json(doc_dict: dict) -> dict:
    texts = doc_dict.get("texts")
    if not texts:
        return doc_dict

    start = next(
        (i for i, item in enumerate(texts)
         if re.search(r"Average [Mm]onthly [Uu]se", _normalize_spaces(item.get("text", "")))),
        None,
    )
    if start is None:
        return doc_dict

    end = next(
        (i for i in range(start + 1, len(texts))
         if _REAL_PRICING_START.match(_normalize_spaces(texts[i].get("text", "")))),
        len(texts),
    )

    result = dict(doc_dict)
    result["texts"] = texts[:start] + texts[end:]
    return result


def fetch_pdf_json(url: str) -> dict:
    if not url:
        return {}
    try:
        converter = DocumentConverter()
        result = converter.convert(url)
        return result.document.export_to_dict()
    except Exception:
        return {}


def save_pdf_json(plan_id: str, doc_dict: dict, directory: Path) -> None:
    if not doc_dict:
        return
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{plan_id}.json").write_text(json.dumps(doc_dict, indent=2), encoding="utf-8")


def _table_to_text(table: dict) -> str:
    cells = table.get("data", {}).get("table_cells", [])
    if not cells:
        return ""
    rows: dict[int, list] = {}
    for cell in cells:
        r = cell.get("start_row_offset_idx", 0)
        rows.setdefault(r, []).append((cell.get("start_col_offset_idx", 0), cell.get("text", "")))
    lines = []
    for r in sorted(rows):
        row_cells = sorted(rows[r], key=lambda x: x[0])
        lines.append(" | ".join(text for _, text in row_cells if text))
    return "\n".join(lines)


def json_to_llm_text(doc_dict: dict) -> str:
    if not doc_dict:
        return ""
    filtered = strip_efl_summary_table_json(doc_dict)
    parts = []
    for item in filtered.get("texts", []):
        t = _normalize_spaces(item.get("text", ""))
        if t:
            parts.append(t)
    for table in filtered.get("tables", []):
        t = _table_to_text(table)
        if t:
            parts.append(t)
    return "\n\n".join(parts)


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


def normalize_pricing_units(pricing: dict) -> dict:
    if pricing is None:
        return None
    result = dict(pricing)
    if result.get("energy_rate_per_kwh") is not None and result["energy_rate_per_kwh"] > 1.0:
        result["energy_rate_per_kwh"] = result["energy_rate_per_kwh"] / 100
    if result.get("tiered_rates"):
        normalized_tiers = []
        for tier in result["tiered_rates"]:
            t = dict(tier)
            if t.get("rate_per_kwh") is not None and t["rate_per_kwh"] > 1.0:
                t["rate_per_kwh"] = t["rate_per_kwh"] / 100
            normalized_tiers.append(t)
        result["tiered_rates"] = normalized_tiers
    return result


def parse_pricing(raw_text: str, client, model: str, provider: str) -> tuple:
    try:
        raw_response = call_llm(client, model, provider, raw_text)
        pricing = json.loads(raw_response)
        if not REQUIRED_KEYS.issubset(pricing.keys()):
            return None, "pending_review"
        return normalize_pricing_units(pricing), "verified"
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
    efl_json_dir = RAW_DIR / "efl-json"
    prev_by_id: dict = {}
    if prev_parsed_path.exists():
        prev_by_id = {p["plan_id"]: p for p in json.loads(prev_parsed_path.read_text())}

    converter = DocumentConverter()
    client, model, provider = make_llm_client()
    results = []
    skipped = parsed = 0
    total = len(raw_plans)

    for i, row in enumerate(raw_plans, 1):
        plan_id = row.get("idKey", "").strip()
        fees = row.get("Fees/Credits", "") or ""
        terms = row.get("SpecialTerms", "") or ""
        facts_url = row.get("FactsURL", "").strip()

        try:
            pdf_json = converter.convert(facts_url).document.export_to_dict() if facts_url else {}
        except Exception:
            pdf_json = {}

        save_pdf_json(plan_id, pdf_json, efl_json_dir)
        pricing_hash = compute_hash(fees, terms, json.dumps(pdf_json, sort_keys=True))

        if plan_id in prev_by_id and prev_by_id[plan_id].get("pricing_hash") == pricing_hash:
            results.append(prev_by_id[plan_id])
            skipped += 1
            continue

        user_text = build_pricing_prompt(json_to_llm_text(pdf_json), fees, terms)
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
