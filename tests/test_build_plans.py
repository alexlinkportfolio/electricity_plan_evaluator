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
