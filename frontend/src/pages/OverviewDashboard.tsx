import React from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import {
  Activity,
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  HeartPulse,
  Route as RouteIcon,
  ScanEye,
  Wrench,
} from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { AnimatedNumber, Badge, LoadingSkeleton, severityVariant } from "@/components/ui/Primitives";
import { api } from "@/services/api";
import type { DashboardOverview } from "@/types";
import { formatINR, humanize } from "@/utilities/cn";

const SEVERITY_COLORS: Record<string, string> = {
  critical: "#A64B2A",
  high: "#C8794B",
  medium: "#D2A278",
  low: "#A8B7A3",
};

export const OverviewDashboard: React.FC = () => {
  const { data, isLoading } = useQuery({
    queryKey: ["dashboard-overview"],
    queryFn: async () => (await api.get<DashboardOverview>("/analytics/overview/")).data,
  });

  if (isLoading || !data) {
    return <LoadingSkeleton rows={6} />;
  }

  const k = data.kpis;
  const kpiCards = [
    { label: "Registered Road Segments", value: k.registered_segments || k.registered_roads, sub: `${k.registered_roads} corridors active`, icon: RouteIcon, accent: "#17392B" },
    { label: "Total Detected Damages", value: k.total_damages, sub: `${k.total_inspections} inspections logged`, icon: ScanEye, accent: "#C8794B" },
    { label: "Critical Risk Areas", value: k.critical_damages, sub: "Immediate engineering review", icon: AlertTriangle, accent: "#A64B2A" },
    { label: "Pending Maintenance", value: k.pending_repairs, sub: `${k.open_complaints} citizen reports open`, icon: Wrench, accent: "#B76D45" },
    { label: "Completed Repairs", value: k.completed_repairs, sub: formatINR(k.actual_expenditure_inr || k.estimated_expenditure_inr) + " tracked", icon: CheckCircle2, accent: "#17392B" },
    { label: "Avg. Road Health Index", value: k.avg_health_index, decimals: 1, suffix: "/100", sub: "Composite pavement index", icon: HeartPulse, accent: "#102B20" },
  ];

  const sevChartData = data.severity_distribution.map((s) => ({
    name: humanize(s.level),
    level: s.level,
    value: s.count,
  }));

  return (
    <div className="space-y-6">
      {/* Cinematic Hero Banner matching Section 6 */}
      <motion.section
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45 }}
        className="relative rounded-2xl overflow-hidden bg-[#102B20] text-[#F5F2E9] min-h-[260px] md:min-h-[300px] flex items-center border border-[#1E4735] shadow-lg"
      >
        <img
          src="/images/hero-road-inspection.jpg"
          alt="Weathered asphalt road corridor showing pothole and fatigue cracking"
          className="absolute inset-0 w-full h-full object-cover opacity-52"
        />
        <div className="absolute inset-0 bg-gradient-to-r from-[#102B20] via-[#102B20]/86 to-[#102B20]/25" />
        <div className="relative z-10 p-7 md:p-11 max-w-2xl">
          <div className="flex flex-wrap items-center gap-2 mb-3">
            <span className="text-[10px] uppercase tracking-[0.22em] font-semibold text-[#C8794B]">
              Executive Monitoring Console
            </span>
            {data.demo_mode && (
              <span className="text-[10px] px-2 py-0.5 rounded-full bg-[#C8794B]/20 text-[#F5D3B8] border border-[#C8794B]/40">
                Demo Municipal Data
              </span>
            )}
          </div>
          <h1 className="font-editorial text-4xl md:text-5xl font-semibold leading-[1.06] tracking-tight">
            See Every Road. Predict Every Risk.
          </h1>
          <p className="text-sm text-[#D7DFD3] mt-3 leading-relaxed max-w-xl">
            Intelligent road infrastructure monitoring powered by computer vision, predictive analytics, and automated
            maintenance intelligence.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link
              to="/app/detection"
              className="px-5 py-2.5 rounded-full bg-[#C8794B] hover:bg-[#B76D45] text-white text-xs font-semibold inline-flex items-center gap-2 transition-colors"
            >
              Start Detection <ArrowRight className="w-3.5 h-3.5" />
            </Link>
            <Link
              to="/app/roads"
              className="px-5 py-2.5 rounded-full bg-[#F5F2E9]/10 hover:bg-[#F5F2E9]/20 border border-[#F5F2E9]/30 text-[#F5F2E9] text-xs font-semibold transition-colors"
            >
              Explore Road Registry
            </Link>
          </div>
        </div>
      </motion.section>

      {/* 6 Compact Editorial Metric Cards */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {kpiCards.map((card, i) => {
          const Icon = card.icon;
          return (
            <motion.div
              key={card.label}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.04 }}
              className="re-card p-4 flex flex-col justify-between hover:border-[#C8794B]/55 transition-colors"
            >
              <div className="flex items-start justify-between gap-2">
                <span className="text-[11px] font-medium text-[#5C635C] dark:text-[#A8B7A3] leading-snug">
                  {card.label}
                </span>
                <span className="p-1.5 rounded-lg bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)] shrink-0">
                  <Icon className="w-3.5 h-3.5" style={{ color: card.accent }} />
                </span>
              </div>
              <div className="font-editorial text-3xl font-semibold text-[#102B20] dark:text-[#F5F2E9] mt-3">
                <AnimatedNumber value={card.value} decimals={card.decimals ?? 0} suffix={card.suffix ?? ""} />
              </div>
              <div className="text-[11px] text-[#6F766F] dark:text-[#A8B7A3] mt-1">{card.sub}</div>
            </motion.div>
          );
        })}
      </section>

      {/* Primary Charts Row: Light Area Trend + Dark Forest-Green Severity Card */}
      <section className="grid lg:grid-cols-12 gap-5">
        <div className="lg:col-span-8 re-card p-5 md:p-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="font-editorial text-2xl font-semibold text-[#102B20] dark:text-[#F5F2E9]">
                Road Damage Trends
              </h2>
              <p className="text-xs text-[#5C635C] dark:text-[#A8B7A3]">Monthly detected defects from live database records</p>
            </div>
            <Badge variant="sage">DB Live</Badge>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data.monthly_detections}>
                <defs>
                  <linearGradient id="reArea" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#C8794B" stopOpacity={0.35} />
                    <stop offset="95%" stopColor="#C8794B" stopOpacity={0.02} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD2" />
                <XAxis dataKey="month" tick={{ fontSize: 11, fill: "#5C635C" }} />
                <YAxis tick={{ fontSize: 11, fill: "#5C635C" }} allowDecimals={false} />
                <Tooltip
                  contentStyle={{ background: "#102B20", border: "1px solid #C8794B", borderRadius: 10, color: "#F5F2E9", fontSize: 12 }}
                />
                <Area type="monotone" dataKey="count" stroke="#C8794B" strokeWidth={2.5} fillOpacity={1} fill="url(#reArea)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-4 re-card-dark p-5 md:p-6 flex flex-col">
          <div className="flex items-center justify-between mb-2">
            <div>
              <div className="text-[10px] uppercase tracking-[0.2em] text-[#C8794B] font-semibold">Risk Profile</div>
              <h2 className="font-editorial text-2xl font-semibold">Severity Distribution</h2>
            </div>
            <Activity className="w-4 h-4 text-[#A8B7A3]" />
          </div>
          <div className="h-48 flex-1">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={sevChartData} dataKey="value" nameKey="name" innerRadius={50} outerRadius={76} paddingAngle={3}>
                  {sevChartData.map((entry) => (
                    <Cell key={entry.level} fill={SEVERITY_COLORS[entry.level] || "#A8B7A3"} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ background: "#FAF8F2", border: "1px solid #D8D1C1", borderRadius: 8, color: "#102B20", fontSize: 12 }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-2 gap-2 mt-2">
            {sevChartData.map((s) => (
              <div key={s.level} className="flex items-center justify-between px-2.5 py-1.5 rounded-lg bg-[#102B20]/60 text-xs">
                <span className="inline-flex items-center gap-1.5">
                  <span className="w-2.5 h-2.5 rounded-full" style={{ background: SEVERITY_COLORS[s.level] || "#A8B7A3" }} />
                  {s.name}
                </span>
                <span className="font-semibold">{s.value}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Secondary Row: Ward-wise Analysis + Recent Detections */}
      <section className="grid lg:grid-cols-12 gap-5">
        <div className="lg:col-span-6 re-card p-5 md:p-6">
          <h2 className="font-editorial text-2xl font-semibold text-[#102B20] dark:text-[#F5F2E9]">
            Ward-wise Damage Analysis
          </h2>
          <p className="text-xs text-[#5C635C] dark:text-[#A8B7A3] mb-4">Defect concentration across municipal wards</p>
          <div className="h-60">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.ward_distribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E5DFD2" />
                <XAxis dataKey="ward_label" tick={{ fontSize: 10, fill: "#5C635C" }} />
                <YAxis tick={{ fontSize: 11, fill: "#5C635C" }} allowDecimals={false} />
                <Tooltip contentStyle={{ background: "#102B20", border: "none", borderRadius: 8, color: "#F5F2E9", fontSize: 12 }} />
                <Bar dataKey="damage_count" name="Damages" fill="#17392B" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="lg:col-span-6 re-card p-5 md:p-6">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="font-editorial text-2xl font-semibold text-[#102B20] dark:text-[#F5F2E9]">
                Recent Detections
              </h2>
              <p className="text-xs text-[#5C635C] dark:text-[#A8B7A3]">Latest cataloged road defects with transparency tags</p>
            </div>
            <Link to="/app/severity" className="text-xs font-semibold text-[#C8794B] hover:underline">
              View all
            </Link>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="text-left text-[#6F766F] border-b border-[var(--re-border)]">
                  <th className="py-2 pr-2 font-medium">Defect</th>
                  <th className="py-2 pr-2 font-medium">Corridor</th>
                  <th className="py-2 pr-2 font-medium">Conf.</th>
                  <th className="py-2 pr-2 font-medium">Severity</th>
                  <th className="py-2 font-medium">Source</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--re-border)]">
                {data.recent_detections.map((d) => (
                  <tr key={d.id} className="hover:bg-[#FAF8F2] dark:hover:bg-[#102B20]/40">
                    <td className="py-2.5 pr-2 font-semibold text-[#102B20] dark:text-[#F5F2E9]">{d.category__name}</td>
                    <td className="py-2.5 pr-2 text-[#5C635C] dark:text-[#A8B7A3]">{d.road__road_code || "Unassigned"}</td>
                    <td className="py-2.5 pr-2">{Math.round(d.confidence * 100)}%</td>
                    <td className="py-2.5 pr-2">
                      <Badge variant={severityVariant(d.severity_assessment__level)}>
                        {humanize(d.severity_assessment__level)} ({Math.round(d.severity_assessment__score || 0)})
                      </Badge>
                    </td>
                    <td className="py-2.5 text-[10px] uppercase tracking-wider text-[#6F766F]">
                      {d.measurement_source === "field_verified" ? "Verified" : "Estimated"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>
    </div>
  );
};
