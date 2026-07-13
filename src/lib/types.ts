export interface MinUsageFee {
  applies_under_kwh: number;
  fee_amount: number;
}

export interface BillCredit {
  min_kwh: number;
  max_kwh: number | null;
  credit_amount: number;
}

export interface TieredRate {
  min_kwh: number;
  max_kwh: number | null;
  rate_per_kwh: number;
}

export interface Pricing {
  base_charge: number | null;
  energy_rate_per_kwh: number | null;
  min_usage_fee: MinUsageFee | null;
  bill_credits: BillCredit[] | null;
  tiered_rates: TieredRate[] | null;
}

export interface CsvFallback {
  avg_500_kwh: number | null;
  avg_1000_kwh: number | null;
  avg_2000_kwh: number | null;
}

export type ParseStatus = "verified" | "pending_review";

export type TduName = "Oncor" | "CenterPoint" | "TNMP" | "AEP Central" | "AEP North";

export interface Plan {
  plan_id: string;
  provider_name: string;
  plan_name: string;
  tdu: TduName;
  term_months: number | null;
  cancellation_fee: number | null;
  renewable_pct: number | null;
  enroll_url: string;
  facts_url: string;
  parse_status: ParseStatus;
  pricing_hash: string;
  pricing: Pricing | null;
  csv_fallback: CsvFallback;
}

export interface PlansData {
  generated_at: string;
  plans: Plan[];
}

export interface TduRate {
  customer_charge: number;
  delivery_rate_per_kwh: number;
}

export type TduRates = Record<TduName, TduRate>;

export interface Seasonality {
  all: number[];
}

export interface AnnualBillResult {
  monthly: number[];
  total: number;
  is_estimate: boolean;
}

export interface Filters {
  contract_months: number | null;
  renewable_only: boolean;
  renewable_min_pct: number | null;
  max_etf: number | null;
}

export type UsageProfile = "small" | "medium" | "large" | "custom";

export const USAGE_KWH: Record<UsageProfile, number> = {
  small: 5000,
  medium: 9000,
  large: 14400,
  custom: 0,
};
