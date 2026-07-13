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
    curve[6] = 2.0;
    curve[0] = 0.5;
    const result = calculateAnnualBill(12000, plan, TDU_RATES, { all: curve });
    expect(result.monthly[6]).toBeGreaterThan(result.monthly[0]);
  });
});
