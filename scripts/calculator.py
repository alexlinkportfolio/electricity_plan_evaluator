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
