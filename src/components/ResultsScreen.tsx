import { useState, useMemo } from "react";
import type { Plan, TduName, TduRates, Seasonality } from "../lib/types";
import { calculateAnnualBill, estimateFromFallback } from "../lib/calculator";
import PlanCard from "./PlanCard";

interface Props {
  plans: Plan[];
  tdu: TduName;
  annualKwh: number;
  tduRates: TduRates;
  seasonality: Seasonality;
  onEdit: () => void;
}

const CONTRACT_OPTIONS = [
  { label: "Any", value: null },
  { label: "1 year", value: 12 },
  { label: "2 year", value: 24 },
  { label: "Month-to-month", value: 1 },
];

const RENEWABLE_OPTIONS = [
  { label: "Any", min: null as number | null, only100: false },
  { label: "100% only", min: null as number | null, only100: true },
  { label: "50%+", min: 50, only100: false },
];

const ETF_OPTIONS = [
  { label: "Any", max: null as number | null },
  { label: "$0 only", max: 0 },
  { label: "Under $100", max: 99 },
];

export default function ResultsScreen({ plans, tdu, annualKwh, tduRates, seasonality, onEdit }: Props) {
  const [contractFilter, setContractFilter] = useState<number | null>(null);
  const [renewableFilter, setRenewableFilter] = useState(0);
  const [etfFilter, setEtfFilter] = useState(0);
  const [openFilter, setOpenFilter] = useState<string | null>(null);

  const rankedPlans = useMemo(() => {
    const tduPlans = plans.filter((p) => p.tdu === tdu);
    const withCosts = tduPlans.map((plan) => {
      const result =
        plan.parse_status === "verified" && plan.pricing
          ? calculateAnnualBill(annualKwh, plan, tduRates, seasonality)
          : estimateFromFallback(annualKwh, plan);
      return { plan, result };
    });
    return withCosts.sort((a, b) => a.result.total - b.result.total);
  }, [plans, tdu, annualKwh, tduRates, seasonality]);

  const filtered = useMemo(() => {
    return rankedPlans.filter(({ plan }) => {
      if (contractFilter !== null && plan.term_months !== contractFilter) return false;
      const rOpt = RENEWABLE_OPTIONS[renewableFilter];
      if (rOpt.only100 && plan.renewable_pct !== 100) return false;
      if (rOpt.min !== null && (plan.renewable_pct ?? 0) < rOpt.min) return false;
      const eOpt = ETF_OPTIONS[etfFilter];
      if (eOpt.max !== null && (plan.cancellation_fee ?? 0) > eOpt.max) return false;
      return true;
    });
  }, [rankedPlans, contractFilter, renewableFilter, etfFilter]);

  function FilterButton({ label, isOpen, onClick }: { label: string; isOpen: boolean; onClick: () => void }) {
    return (
      <button
        onClick={onClick}
        style={{
          padding: "3px 10px",
          fontSize: 12,
          borderRadius: 4,
          border: "1px solid #cbd5e1",
          background: isOpen ? "#eff6ff" : "#fff",
          cursor: "pointer",
        }}
      >
        {label}
      </button>
    );
  }

  return (
    <div style={{ maxWidth: 720, margin: "0 auto", padding: "0 0 32px" }}>
      <div
        style={{
          background: "#f8fafc",
          borderBottom: "1px solid #e2e8f0",
          padding: "12px 16px",
          display: "flex",
          gap: 12,
          alignItems: "center",
          flexWrap: "wrap",
        }}
      >
        <span style={{ fontSize: 13, fontWeight: 500 }}>
          {tdu} · {(annualKwh / 1000).toFixed(0)}k kWh/yr
        </span>
        <button
          onClick={onEdit}
          style={{ fontSize: 12, padding: "4px 10px", borderRadius: 4, border: "1px solid #cbd5e1", background: "#fff", cursor: "pointer" }}
        >
          Edit
        </button>
        <div style={{ marginLeft: "auto", display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
          <span style={{ fontSize: 12, opacity: 0.6 }}>Filters:</span>

          <div style={{ position: "relative" }}>
            <FilterButton
              label={`Contract: ${contractFilter ? contractFilter + " mo" : "Any"}`}
              isOpen={openFilter === "contract"}
              onClick={() => setOpenFilter(openFilter === "contract" ? null : "contract")}
            />
            {openFilter === "contract" && (
              <div style={{ position: "absolute", top: "100%", left: 0, background: "#fff", border: "1px solid #e2e8f0", borderRadius: 6, zIndex: 10, padding: 4, minWidth: 120 }}>
                {CONTRACT_OPTIONS.map((o) => (
                  <div
                    key={String(o.value)}
                    onClick={() => { setContractFilter(o.value); setOpenFilter(null); }}
                    style={{ padding: "6px 10px", cursor: "pointer", fontSize: 13, background: contractFilter === o.value ? "#eff6ff" : "transparent" }}
                  >
                    {o.label}
                  </div>
                ))}
              </div>
            )}
          </div>

          <div style={{ position: "relative" }}>
            <FilterButton
              label={`Renewable: ${RENEWABLE_OPTIONS[renewableFilter].label}`}
              isOpen={openFilter === "renewable"}
              onClick={() => setOpenFilter(openFilter === "renewable" ? null : "renewable")}
            />
            {openFilter === "renewable" && (
              <div style={{ position: "absolute", top: "100%", left: 0, background: "#fff", border: "1px solid #e2e8f0", borderRadius: 6, zIndex: 10, padding: 4, minWidth: 120 }}>
                {RENEWABLE_OPTIONS.map((o, i) => (
                  <div
                    key={o.label}
                    onClick={() => { setRenewableFilter(i); setOpenFilter(null); }}
                    style={{ padding: "6px 10px", cursor: "pointer", fontSize: 13, background: renewableFilter === i ? "#eff6ff" : "transparent" }}
                  >
                    {o.label}
                  </div>
                ))}
              </div>
            )}
          </div>

          <div style={{ position: "relative" }}>
            <FilterButton
              label={`ETF: ${ETF_OPTIONS[etfFilter].label}`}
              isOpen={openFilter === "etf"}
              onClick={() => setOpenFilter(openFilter === "etf" ? null : "etf")}
            />
            {openFilter === "etf" && (
              <div style={{ position: "absolute", top: "100%", left: 0, background: "#fff", border: "1px solid #e2e8f0", borderRadius: 6, zIndex: 10, padding: 4, minWidth: 120 }}>
                {ETF_OPTIONS.map((o, i) => (
                  <div
                    key={o.label}
                    onClick={() => { setEtfFilter(i); setOpenFilter(null); }}
                    style={{ padding: "6px 10px", cursor: "pointer", fontSize: 13, background: etfFilter === i ? "#eff6ff" : "transparent" }}
                  >
                    {o.label}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      <div style={{ padding: "10px 16px", fontSize: 13, opacity: 0.6 }}>
        {filtered.length} plans found
      </div>

      <div style={{ padding: "0 16px", display: "flex", flexDirection: "column", gap: 10 }}>
        {filtered.map(({ plan, result }, i) => (
          <PlanCard key={plan.plan_id} rank={i + 1} plan={plan} result={result} />
        ))}
        {filtered.length === 0 && (
          <div style={{ textAlign: "center", padding: 32, opacity: 0.5 }}>
            No plans match the current filters.
          </div>
        )}
      </div>

      <div style={{ padding: "12px 16px", fontSize: 11, opacity: 0.5, textAlign: "center" }}>
        Costs include TDU delivery charges. Ranked by 12-month true cost. Data updated daily.
      </div>
    </div>
  );
}
