import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Download, FileSpreadsheet, FileText, Printer } from "lucide-react";
import { LoadingSkeleton, SectionHeader } from "@/components/ui/Primitives";
import { api, downloadAuthedFile, extractList } from "@/services/api";
import type { DashboardOverview, Ward } from "@/types";
import { formatINR } from "@/utilities/cn";

export const AnalyticsPage: React.FC = () => {
  const [ward, setWard] = useState("");
  const [severity, setSeverity] = useState("");

  const { data: wards } = useQuery({ queryKey: ["wards"], queryFn: async () => extractList<Ward>((await api.get("/wards/")).data) });
  const { data, isLoading } = useQuery({
    queryKey: ["analytics-studio", ward],
    queryFn: async () => (await api.get<DashboardOverview>("/analytics/overview/", { params: { ward: ward || undefined } })).data,
  });

  const exportUrl = (fmt: "pdf" | "csv" | "xlsx") => {
    const params = new URLSearchParams();
    if (ward) params.set("ward", ward);
    if (severity) params.set("severity", severity);
    return `/analytics/export/${fmt}/${params.toString() ? `?${params.toString()}` : ""}`;
  };

  if (isLoading || !data) return <LoadingSkeleton rows={6} />;

  return (
    <div className="space-y-6">
      <SectionHeader
        eyebrow="Module 11"
        title="Analytics & Reporting Studio"
        subtitle="Live database analytics with ward and severity filters, printable views, and PDF / CSV / Excel exports."
        actions={
          <div className="flex flex-wrap gap-2 no-print">
            <button onClick={() => downloadAuthedFile(exportUrl("pdf"), "roadeye_report.pdf")} className="px-3.5 py-2 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold inline-flex items-center gap-1.5">
              <FileText className="w-3.5 h-3.5" /> PDF
            </button>
            <button onClick={() => downloadAuthedFile(exportUrl("csv"), "roadeye_report.csv")} className="px-3.5 py-2 rounded-full border border-[var(--re-border)] bg-white text-xs font-semibold inline-flex items-center gap-1.5">
              <Download className="w-3.5 h-3.5" /> CSV
            </button>
            <button onClick={() => downloadAuthedFile(exportUrl("xlsx"), "roadeye_report.xlsx")} className="px-3.5 py-2 rounded-full border border-[var(--re-border)] bg-white text-xs font-semibold inline-flex items-center gap-1.5">
              <FileSpreadsheet className="w-3.5 h-3.5" /> Excel
            </button>
            <button onClick={() => window.print()} className="px-3.5 py-2 rounded-full border border-[var(--re-border)] bg-white text-xs font-semibold inline-flex items-center gap-1.5">
              <Printer className="w-3.5 h-3.5" /> Print
            </button>
          </div>
        }
      />

      <div className="re-card p-4 flex flex-wrap gap-3 items-center no-print">
        <select value={ward} onChange={(e) => setWard(e.target.value)} className="h-9 px-3 rounded-lg bg-[#FAF8F2] border border-[var(--re-border)] text-xs">
          <option value="">All Wards</option>
          {wards?.map((w) => <option key={w.id} value={w.id}>Ward {w.ward_number} — {w.name}</option>)}
        </select>
        <select value={severity} onChange={(e) => setSeverity(e.target.value)} className="h-9 px-3 rounded-lg bg-[#FAF8F2] border border-[var(--re-border)] text-xs">
          <option value="">All Severities (Export)</option>
          {["critical", "high", "medium", "low"].map((s) => <option key={s} value={s}>{s.toUpperCase()}</option>)}
        </select>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Total Expenditure Est.", value: formatINR(data.kpis.estimated_expenditure_inr) },
          { label: "Actual Verified Spend", value: formatINR(data.kpis.actual_expenditure_inr) },
          { label: "Avg. Health Index", value: `${data.kpis.avg_health_index}/100` },
          { label: "Completed / Pending", value: `${data.kpis.completed_repairs} / ${data.kpis.pending_repairs}` },
        ].map((card) => (
          <div key={card.label} className="re-card p-4">
            <div className="text-[11px] text-[#6F766F]">{card.label}</div>
            <div className="font-editorial text-3xl font-semibold text-[#102B20] dark:text-[#F5F2E9] mt-1">{card.value}</div>
          </div>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-5">
        <div className="re-card p-5">
          <h2 className="font-editorial text-2xl font-semibold mb-3">Defects by Category</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.category_distribution} layout="vertical" margin={{ left: 30 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD2" />
                <XAxis type="number" allowDecimals={false} tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="category__name" width={135} tick={{ fontSize: 10 }} />
                <Tooltip />
                <Bar dataKey="count" radius={[0, 6, 6, 0]}>
                  {data.category_distribution.map((c, idx) => (
                    <Cell key={c.defect_code} fill={c.category__color_hex || (idx % 2 === 0 ? "#C8794B" : "#17392B")} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="re-card-dark p-5">
          <h2 className="font-editorial text-2xl font-semibold mb-3">Ward Health Index Comparison</h2>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.ward_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#285140" />
                <XAxis dataKey="ward_label" tick={{ fontSize: 10, fill: "#D7DFD3" }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 10, fill: "#D7DFD3" }} />
                <Tooltip contentStyle={{ background: "#FAF8F2", color: "#102B20", borderRadius: 8 }} />
                <Bar dataKey="avg_health" name="Avg Health" fill="#C8794B" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
};
