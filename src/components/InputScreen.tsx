import { useState } from "react";
import type { TduName, UsageProfile } from "../lib/types";
import { USAGE_KWH } from "../lib/types";

interface SubmitPayload {
  zip: string;
  tdu: TduName;
  annual_kwh: number;
}

interface Props {
  zipTduMap: Record<string, TduName>;
  onSubmit: (payload: SubmitPayload) => void;
}

const PROFILES: { label: string; value: UsageProfile }[] = [
  { label: "Small apartment", value: "small" },
  { label: "Medium home", value: "medium" },
  { label: "Large home", value: "large" },
  { label: "Custom", value: "custom" },
];

export default function InputScreen({ zipTduMap, onSubmit }: Props) {
  const [zip, setZip] = useState("");
  const [profile, setProfile] = useState<UsageProfile>("medium");
  const [customKwh, setCustomKwh] = useState(9000);

  const tdu = zipTduMap[zip] ?? null;
  const zipError = zip.length === 5 && !tdu ? "ZIP code not found in deregulated area" : null;

  function handleSubmit() {
    if (!tdu) return;
    const annual_kwh = profile === "custom" ? customKwh : USAGE_KWH[profile];
    onSubmit({ zip, tdu, annual_kwh });
  }

  return (
    <div style={{ maxWidth: 480, margin: "0 auto", padding: 24 }}>
      <h1 style={{ fontSize: 22, fontWeight: 700, marginBottom: 24 }}>
        Texas Energy Price Optimizer
      </h1>

      <label style={{ display: "block", marginBottom: 16 }}>
        <div style={{ fontWeight: 600, marginBottom: 6 }}>ZIP Code</div>
        <input
          placeholder="ZIP code"
          value={zip}
          maxLength={5}
          onChange={(e) => setZip(e.target.value.replace(/\D/g, ""))}
          style={{ width: "100%", padding: "8px 12px", borderRadius: 6, border: "1px solid #cbd5e1", fontSize: 15 }}
        />
        {tdu && (
          <div style={{ marginTop: 6, fontSize: 13, color: "#16a34a" }}>
            ✓ {tdu} service area
          </div>
        )}
        {zipError && (
          <div style={{ marginTop: 6, fontSize: 13, color: "#dc2626" }}>{zipError}</div>
        )}
      </label>

      <div style={{ fontWeight: 600, marginBottom: 8 }}>Usage Profile</div>
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 16 }}>
        {PROFILES.map(({ label, value }) => (
          <button
            key={value}
            onClick={() => setProfile(value)}
            style={{
              padding: "8px 14px",
              borderRadius: 6,
              border: profile === value ? "2px solid #2563eb" : "1px solid #cbd5e1",
              background: profile === value ? "#eff6ff" : "#fff",
              fontWeight: profile === value ? 600 : 400,
              cursor: "pointer",
              fontSize: 13,
            }}
          >
            {label}
            {value !== "custom" && (
              <span style={{ opacity: 0.6, fontSize: 11, display: "block" }}>
                {(USAGE_KWH[value] / 1000).toFixed(0)}k kWh/yr
              </span>
            )}
          </button>
        ))}
      </div>

      {profile === "custom" && (
        <label style={{ display: "block", marginBottom: 16 }}>
          <div style={{ fontWeight: 600, marginBottom: 6 }}>Annual Usage (kWh)</div>
          <input
            type="number"
            value={customKwh}
            min={1000}
            max={50000}
            onChange={(e) => setCustomKwh(Number(e.target.value))}
            style={{ width: "100%", padding: "8px 12px", borderRadius: 6, border: "1px solid #cbd5e1", fontSize: 15 }}
          />
        </label>
      )}

      <button
        onClick={handleSubmit}
        disabled={!tdu}
        style={{
          width: "100%",
          padding: "12px",
          background: tdu ? "#2563eb" : "#94a3b8",
          color: "#fff",
          border: "none",
          borderRadius: 6,
          fontSize: 15,
          fontWeight: 600,
          cursor: tdu ? "pointer" : "not-allowed",
        }}
      >
        Compare Plans →
      </button>
    </div>
  );
}
