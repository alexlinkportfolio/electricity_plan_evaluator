import type { Plan, AnnualBillResult } from "../lib/types";

interface Props {
  rank: number;
  plan: Plan;
  result: AnnualBillResult;
}

function fmt(n: number): string {
  return "$" + Math.round(n).toLocaleString("en-US");
}

export default function PlanCard({ rank, plan, result }: Props) {
  const isEstimate = result.is_estimate;
  const totalLabel = isEstimate ? `~${fmt(result.total)}` : fmt(result.total);
  const avgMonthly = result.total / 12;
  const avgLabel = isEstimate ? `~${fmt(avgMonthly)}` : fmt(avgMonthly);

  return (
    <div
      style={{
        border: rank === 1 ? "2px solid #2563eb" : "1px solid #e2e8f0",
        borderRadius: 10,
        padding: "14px 16px",
        display: "flex",
        alignItems: "center",
        gap: 16,
        flexWrap: "wrap",
        opacity: isEstimate ? 0.9 : 1,
        background: "#fff",
      }}
    >
      <div
        style={{
          fontSize: 11,
          fontWeight: 700,
          textTransform: "uppercase",
          color: rank === 1 ? "#2563eb" : undefined,
          opacity: rank === 1 ? 1 : 0.5,
          minWidth: 60,
        }}
      >
        #{rank}{rank === 1 ? " Best" : ""}
      </div>

      <div style={{ flex: 1, minWidth: 160 }}>
        <div style={{ fontWeight: 600, fontSize: 14 }}>{plan.plan_name}</div>
        <div style={{ fontSize: 12, opacity: 0.6 }}>
          {plan.provider_name} · {plan.term_months ?? "?"} months
        </div>
        {isEstimate && (
          <div
            style={{
              fontSize: 11,
              background: "#fef3c7",
              color: "#d97706",
              borderRadius: 4,
              padding: "2px 6px",
              display: "inline-block",
              marginTop: 4,
            }}
          >
            ⚠ Estimated pricing — under review
          </div>
        )}
      </div>

      <div style={{ display: "flex", gap: 16, flexWrap: "wrap", alignItems: "center" }}>
        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 18, fontWeight: 700 }}>{totalLabel}</div>
          <div style={{ fontSize: 11, opacity: 0.6 }}>/ yr</div>
        </div>
        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 14, fontWeight: 600 }}>{avgLabel}</div>
          <div style={{ fontSize: 11, opacity: 0.6 }}>avg/mo</div>
        </div>
        {plan.renewable_pct != null && (
          <div style={{ textAlign: "center" }}>
            <div style={{ fontSize: 13 }}>
              {plan.renewable_pct === 100 ? "🌿" : "☀️"} {plan.renewable_pct}%
            </div>
            <div style={{ fontSize: 11, opacity: 0.6 }}>renewable</div>
          </div>
        )}
        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 13 }}>
            {plan.cancellation_fee ? fmt(plan.cancellation_fee) : "$0"}
          </div>
          <div style={{ fontSize: 11, opacity: 0.6 }}>ETF</div>
        </div>
      </div>

      <a
        href={plan.enroll_url}
        target="_blank"
        rel="noopener noreferrer"
        style={{
          background: rank === 1 ? "#2563eb" : "#f1f5f9",
          color: rank === 1 ? "#fff" : "#1e293b",
          padding: "8px 16px",
          borderRadius: 6,
          textDecoration: "none",
          fontSize: 13,
          fontWeight: 600,
          whiteSpace: "nowrap",
        }}
      >
        Enroll →
      </a>
    </div>
  );
}
