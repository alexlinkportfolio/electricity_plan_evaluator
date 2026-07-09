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
