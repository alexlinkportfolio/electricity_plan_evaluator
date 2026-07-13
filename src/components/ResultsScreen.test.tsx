import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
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
  makePlan("B", 0.09, "Oncor", 15, 200, 12),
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
    expect(cards[0].textContent).toContain("B");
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
    expect(screen.queryByText("Plan C")).not.toBeInTheDocument();
  });
});
