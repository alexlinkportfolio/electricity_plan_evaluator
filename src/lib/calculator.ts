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
    monthlyEstimate = (fb.avg_500_kwh ?? 0) * avgMonthly;
  } else if (avgMonthly <= 1000) {
    const t = (avgMonthly - 500) / 500;
    monthlyEstimate =
      ((fb.avg_500_kwh ?? 0) * (1 - t) + (fb.avg_1000_kwh ?? 0) * t) * avgMonthly;
  } else if (avgMonthly <= 2000) {
    const t = (avgMonthly - 1000) / 1000;
    monthlyEstimate =
      ((fb.avg_1000_kwh ?? 0) * (1 - t) + (fb.avg_2000_kwh ?? 0) * t) * avgMonthly;
  } else {
    monthlyEstimate = (fb.avg_2000_kwh ?? 0) * avgMonthly;
  }
  const monthly = Array(12).fill(monthlyEstimate);
  return { monthly, total: monthlyEstimate * 12, is_estimate: true };
}
