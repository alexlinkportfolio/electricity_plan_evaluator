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
