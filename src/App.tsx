import { useState, useEffect } from "react";
import type { PlansData, TduRates, Seasonality, TduName } from "./lib/types";
import InputScreen from "./components/InputScreen";
import ResultsScreen from "./components/ResultsScreen";

interface SearchState {
  zip: string;
  tdu: TduName;
  annual_kwh: number;
}

export default function App() {
  const [plansData, setPlansData] = useState<PlansData | null>(null);
  const [tduRates, setTduRates] = useState<TduRates | null>(null);
  const [seasonality, setSeasonality] = useState<Seasonality | null>(null);
  const [zipTduMap, setZipTduMap] = useState<Record<string, TduName>>({});
  const [search, setSearch] = useState<SearchState | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      fetch("/data/plans.json").then((r) => r.json()),
      fetch("/data/tdu-rates.json").then((r) => r.json()),
      fetch("/data/seasonality.json").then((r) => r.json()),
      fetch("/data/zip-tdu-map.json").then((r) => r.json()),
    ])
      .then(([plans, rates, season, zipMap]) => {
        setPlansData(plans);
        setTduRates(rates);
        setSeasonality(season);
        setZipTduMap(zipMap);
      })
      .catch(() => setError("Failed to load plan data. Please try again later."));
  }, []);

  if (error) {
    return (
      <div style={{ padding: 32, textAlign: "center", color: "#dc2626" }}>{error}</div>
    );
  }

  if (!plansData || !tduRates || !seasonality) {
    return (
      <div style={{ padding: 32, textAlign: "center", opacity: 0.5 }}>Loading plans…</div>
    );
  }

  if (!search) {
    return <InputScreen zipTduMap={zipTduMap} onSubmit={setSearch} />;
  }

  return (
    <ResultsScreen
      plans={plansData.plans}
      tdu={search.tdu}
      annualKwh={search.annual_kwh}
      tduRates={tduRates}
      seasonality={seasonality}
      onEdit={() => setSearch(null)}
    />
  );
}
