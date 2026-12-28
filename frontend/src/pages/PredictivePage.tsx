import React from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Area,
  Bar,
  BarChart,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Info } from "lucide-react";
import { Badge, LoadingSkeleton, SectionHeader } from "@/components/ui/Primitives";
import { api } from "@/services/api";
import { humanize } from "@/utilities/cn";

export const PredictivePage: React.FC = () => {
  const { data, isLoading } = useQuery({
    queryKey: ["predictive-insights"],
    queryFn: async () => (await api.get("/analytics/predictive/")).data,
  });

  if (isLoading || !data) return <LoadingSkeleton rows={6} />;

  const combinedSeries = [
    ...(data.historical_series || []).map((m: any) => ({ month: m.month, actual: m.count, predicted: null, upper: null, lower: null })),
    ...(data.demand_forecast || []).map((f: any) => ({ month: f.month, actual: null, predicted: f.predicted, upper: f.upper, lower: f.lower })),
  ];

  const models = data.model_comparison?.models || {};
  const recommended = data.model_comparison?.recommended_model || "random_forest";
  const featImp = Object.entries(models[recommended]?.feature_importances || {}).map(([name, value]) => ({
    feature: humanize(name),
    importance: Number((Number(value) * 100).toFixed(1)),
  }));

  return (
    <div className="space-y-6">
      <SectionHeader
        eyebrow="Module 10 • Machine Learning"
        title="Predictive Road Maintenance"
        subtitle="Seasonal repair demand forecasting, road deterioration risk projections, and Random Forest vs XGBoost baseline evaluation."
      />

      <div className="re-surface p-4 flex items-center gap-3 text-xs text-[#525A52] dark:text-[#A8B7A3]">
        <Info className="w-4 h-4 text-[#C8794B] shrink-0" />
        <span>{data.transparency_note}</span>
      </div>

      <div className="grid lg:grid-cols-12 gap-5">
        <div className="lg:col-span-8 re-card p-5 md:p-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="font-editorial text-2xl font-semibold">6-Month Repair Demand Forecast</h2>
              <p className="text-xs text-[#5C635C]">Damped trend with Indian monsoon seasonal uplift (Jun–Sep)</p>
            </div>
            <Badge variant="copper">Baseline Forecast</Badge>
          </div>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={combinedSeries}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD2" />
                <XAxis dataKey="month" tick={{ fontSize: 11, fill: "#5C635C" }} />
                <YAxis tick={{ fontSize: 11, fill: "#5C635C" }} />
                <Tooltip contentStyle={{ background: "#102B20", border: "1px solid #C8794B", borderRadius: 8, color: "#F5F2E9", fontSize: 12 }} />
                <Area type="monotone" dataKey="upper" stroke="none" fill="#C8794B" fillOpacity={0.14} name="Upper Band" />
                <Line type="monotone" dataKey="actual" stroke="#102B20" strokeWidth={2.5} dot={{ r: 3 }} name="Historical" />
                <Line type="monotone" dataKey="predicted" stroke="#C8794B" strokeWidth={2.5} strokeDasharray="6 4" dot={{ r: 3 }} name="Forecast" />
              </ComposedChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-4 re-card-dark p-5 space-y-4">
          <div>
            <div className="text-[10px] uppercase tracking-[0.2em] text-[#C8794B] font-semibold">Model Comparison</div>
            <h2 className="font-editorial text-2xl font-semibold">RF vs XGBoost</h2>
            <div className="text-[11px] text-[#A8B7A3]">Source: {data.model_comparison?.data_source} (n={data.model_comparison?.sample_count})</div>
          </div>
          <div className="space-y-2.5">
            {Object.entries(models).map(([key, metrics]: [string, any]) => (
              <div key={key} className={`p-3 rounded-xl border ${key === recommended ? "border-[#C8794B] bg-[#102B20]/70" : "border-[#2A5542] bg-[#102B20]/30"}`}>
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold">{humanize(key)}</span>
                  {key === recommended && <Badge variant="copper">Best RMSE</Badge>}
                </div>
                <div className="grid grid-cols-3 gap-2 mt-2 text-[11px] text-[#D7DFD3]">
                  <div>MAE: <strong>{metrics.mae}</strong></div>
                  <div>RMSE: <strong>{metrics.rmse}</strong></div>
                  <div>R²: <strong>{metrics.r2}</strong></div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid lg:grid-cols-12 gap-5">
        <div className="lg:col-span-5 re-card p-5">
          <h2 className="font-editorial text-2xl font-semibold mb-3">Feature Importance ({humanize(recommended)})</h2>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={featImp} layout="vertical" margin={{ left: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD2" />
                <XAxis type="number" tick={{ fontSize: 10 }} unit="%" />
                <YAxis type="category" dataKey="feature" tick={{ fontSize: 10 }} width={115} />
                <Tooltip />
                <Bar dataKey="importance" fill="#17392B" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-7 re-card p-5">
          <h2 className="font-editorial text-2xl font-semibold mb-3">Projected Deterioration Risk Ranking</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead className="border-b border-[var(--re-border)] text-left text-[#6F766F]">
                <tr>
                  <th className="py-2 pr-2">Corridor</th>
                  <th className="py-2 pr-2">Ward</th>
                  <th className="py-2 pr-2">Current Health</th>
                  <th className="py-2 pr-2">6m Projected</th>
                  <th className="py-2">Risk Score</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--re-border)]">
                {(data.high_risk_roads || []).map((r: any) => (
                  <tr key={r.id}>
                    <td className="py-2.5 pr-2">
                      <div className="font-semibold">{r.road_code}</div>
                      <div className="text-[11px] text-[#6F766F]">{r.name}</div>
                    </td>
                    <td className="py-2.5 pr-2">{r.ward}</td>
                    <td className="py-2.5 pr-2">{r.current_health}</td>
                    <td className="py-2.5 pr-2 text-[#A64B2A] font-semibold">{r.projected_6m_health}</td>
                    <td className="py-2.5">
                      <Badge variant={r.risk_score >= 55 ? "critical" : r.risk_score >= 38 ? "high" : "low"}>
                        {r.risk_score}
                      </Badge>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
