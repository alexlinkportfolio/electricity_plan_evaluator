import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import PlanCard from "./PlanCard";
import type { Plan, AnnualBillResult } from "../lib/types";

const VERIFIED_PLAN: Plan = {
  plan_id: "1001",
  provider_name: "Reliant",
  plan_name: "Basic Choice 12",
  tdu: "Oncor",
  term_months: 12,
  cancellation_fee: 150,
  renewable_pct: 100,
  enroll_url: "https://enroll.reliant.com",
  facts_url: "https://facts.reliant.com",
  parse_status: "verified",
  pricing_hash: "abc",
  pricing: { base_charge: 9.95, energy_rate_per_kwh: 0.085, min_usage_fee: null, bill_credits: [], tiered_rates: [] },
  csv_fallback: { avg_500_kwh: 68.5, avg_1000_kwh: 112, avg_2000_kwh: 189 },
};

const PENDING_PLAN: Plan = { ...VERIFIED_PLAN, plan_id: "1002", parse_status: "pending_review", pricing: null };

const VERIFIED_RESULT: AnnualBillResult = {
  monthly: Array(12).fill(150),
  total: 1800,
  is_estimate: false,
};

const ESTIMATE_RESULT: AnnualBillResult = {
  monthly: Array(12).fill(160),
  total: 1920,
  is_estimate: true,
};

describe("PlanCard", () => {
  it("renders plan name and provider", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.getByText("Basic Choice 12")).toBeInTheDocument();
    expect(screen.getByText(/Reliant/)).toBeInTheDocument();
  });

  it("renders annual total for verified plan", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.getByText("$1,800")).toBeInTheDocument();
  });

  it("renders estimate badge for pending_review plan", () => {
    render(<PlanCard rank={2} plan={PENDING_PLAN} result={ESTIMATE_RESULT} />);
    expect(screen.getByText(/Estimated pricing/i)).toBeInTheDocument();
  });

  it("renders tilde prefix on estimate totals", () => {
    render(<PlanCard rank={2} plan={PENDING_PLAN} result={ESTIMATE_RESULT} />);
    expect(screen.getByText(/~\$1,920/)).toBeInTheDocument();
  });

  it("does not show estimate badge for verified plan", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.queryByText(/Estimated pricing/i)).not.toBeInTheDocument();
  });

  it("renders enroll link", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    const link = screen.getByRole("link", { name: /enroll/i });
    expect(link).toHaveAttribute("href", "https://enroll.reliant.com");
  });

  it("shows renewable percentage", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.getByText(/100%/)).toBeInTheDocument();
  });

  it("shows ETF amount", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    const etfValues = screen.getAllByText(/\$150/);
    expect(etfValues.length).toBeGreaterThan(0);
  });

  it("shows #1 Best label for rank 1", () => {
    render(<PlanCard rank={1} plan={VERIFIED_PLAN} result={VERIFIED_RESULT} />);
    expect(screen.getByText(/#1/)).toBeInTheDocument();
  });
});
