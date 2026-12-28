import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, Plus, Search, X } from "lucide-react";
import { Badge, LoadingSkeleton, SectionHeader } from "@/components/ui/Primitives";
import { useDebouncedValue } from "@/hooks/useRoadEyeHooks";
import { api, extractList } from "@/services/api";
import type { Road, Ward } from "@/types";
import { humanize } from "@/utilities/cn";

export const RoadsPage: React.FC = () => {
  const qc = useQueryClient();
  const initialQ = new URLSearchParams(window.location.search).get("q") || "";
  const [search, setSearch] = useState(initialQ);
  const debouncedSearch = useDebouncedValue(search, 250);
  const [category, setCategory] = useState("");
  const [modalOpen, setModalOpen] = useState(false);

  const { data: roads, isLoading } = useQuery({
    queryKey: ["roads", debouncedSearch, category],
    queryFn: async () =>
      extractList<Road>(
        (await api.get("/roads/", { params: { search: debouncedSearch || undefined, category: category || undefined } })).data
      ),
  });

  const { data: wards } = useQuery({
    queryKey: ["wards"],
    queryFn: async () => extractList<Ward>((await api.get("/wards/")).data),
  });

  const [form, setForm] = useState({
    road_code: "",
    name: "",
    category: "arterial",
    surface_type: "bituminous",
    ward: "",
    locality: "",
    length_km: "2.5",
    width_meters: "12.0",
    lanes: "4",
    construction_year: "2020",
    daily_traffic_estimate: "18000",
    near_critical_infra: false,
    start_latitude: "17.4250",
    start_longitude: "78.4150",
    end_latitude: "17.4320",
    end_longitude: "78.4260",
  });

  const createRoad = useMutation({
    mutationFn: async () => {
      const selectedWard = wards?.find((w) => w.id === form.ward);
      const payload = {
        ...form,
        municipality: (selectedWard as any)?.municipality || roads?.[0]?.municipality,
        length_km: Number(form.length_km),
        width_meters: Number(form.width_meters),
        lanes: Number(form.lanes),
        construction_year: Number(form.construction_year),
        daily_traffic_estimate: Number(form.daily_traffic_estimate),
        start_latitude: Number(form.start_latitude),
        start_longitude: Number(form.start_longitude),
        end_latitude: Number(form.end_latitude),
        end_longitude: Number(form.end_longitude),
      };
      return api.post("/roads/", payload);
    },
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["roads"] });
      setModalOpen(false);
    },
  });

  const recalcHealth = useMutation({
    mutationFn: (roadId: string) => api.post(`/roads/${roadId}/recalculate_health/`),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["roads"] });
      void qc.invalidateQueries({ queryKey: ["dashboard-overview"] });
    },
  });

  return (
    <div className="space-y-5">
      <SectionHeader
        eyebrow="Module 04"
        title="Road Asset Registry"
        subtitle="Centralized municipal corridor database with surface metadata, health indices, ward ownership, and traffic importance."
        actions={
          <button
            onClick={() => setModalOpen(true)}
            className="px-4 py-2.5 rounded-full bg-[#102B20] hover:bg-[#17392B] text-[#F5F2E9] text-xs font-semibold inline-flex items-center gap-2"
          >
            <Plus className="w-4 h-4" /> Register Road
          </button>
        }
      />

      <div className="re-card p-4 flex flex-wrap items-center gap-3">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="w-4 h-4 text-[#7B827B] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by road code, name, locality, or ward..."
            className="w-full h-9 pl-9 pr-3 rounded-lg bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)] text-xs focus:outline-none focus:border-[#C8794B]"
          />
        </div>
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="h-9 px-3 rounded-lg bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)] text-xs"
        >
          <option value="">All Categories</option>
          {["national_highway", "state_highway", "arterial", "sub_arterial", "collector", "local"].map((c) => (
            <option key={c} value={c}>{humanize(c)}</option>
          ))}
        </select>
      </div>

      {isLoading ? (
        <LoadingSkeleton rows={6} />
      ) : (
        <div className="re-card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead className="bg-[#FAF8F2] dark:bg-[#102B20] border-b border-[var(--re-border)] text-left text-[#5C635C] dark:text-[#A8B7A3]">
                <tr>
                  <th className="p-3.5 font-semibold">Code</th>
                  <th className="p-3.5 font-semibold">Road Name</th>
                  <th className="p-3.5 font-semibold">Ward</th>
                  <th className="p-3.5 font-semibold">Category / Surface</th>
                  <th className="p-3.5 font-semibold">Dimensions</th>
                  <th className="p-3.5 font-semibold">Health Index</th>
                  <th className="p-3.5 font-semibold">Defects</th>
                  <th className="p-3.5 font-semibold">Traffic/day</th>
                  <th className="p-3.5 font-semibold text-right">Health Sync</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[var(--re-border)]">
                {roads?.map((r) => (
                  <tr key={r.id} className="hover:bg-[#FAF8F2]/80 dark:hover:bg-[#102B20]/40 transition-colors">
                    <td className="p-3.5 font-mono font-semibold text-[#C8794B] whitespace-nowrap">{r.road_code}</td>
                    <td className="p-3.5">
                      <div className="font-semibold text-[#102B20] dark:text-[#F5F2E9]">{r.name}</div>
                      {r.near_critical_infra && (
                        <span className="inline-flex items-center gap-1 text-[10px] text-[#A64B2A] mt-0.5">
                          <AlertTriangle className="w-3 h-3" /> {r.critical_infra_note || "Near critical infrastructure"}
                        </span>
                      )}
                    </td>
                    <td className="p-3.5 whitespace-nowrap">W{r.ward_number} {r.ward_name}</td>
                    <td className="p-3.5">
                      <div>{humanize(r.category)}</div>
                      <div className="text-[11px] text-[#6F766F]">{humanize(r.surface_type)}</div>
                    </td>
                    <td className="p-3.5 whitespace-nowrap">{r.length_km} km × {r.width_meters}m ({r.lanes}L)</td>
                    <td className="p-3.5 whitespace-nowrap">
                      <div className="flex items-center gap-2">
                        <div className="w-16 h-2 rounded-full bg-[#E3DDD0] overflow-hidden">
                          <div
                            className="h-full rounded-full"
                            style={{
                              width: `${Math.max(4, Math.min(100, r.health_index))}%`,
                              backgroundColor: r.health_index >= 75 ? "#17392B" : r.health_index >= 58 ? "#C8794B" : "#A64B2A",
                            }}
                          />
                        </div>
                        <span className="font-semibold">{r.health_index.toFixed(1)}</span>
                      </div>
                    </td>
                    <td className="p-3.5">
                      <Badge variant={r.damage_count >= 3 ? "critical" : r.damage_count >= 1 ? "medium" : "low"}>
                        {r.damage_count}
                      </Badge>
                    </td>
                    <td className="p-3.5 whitespace-nowrap">{r.daily_traffic_estimate.toLocaleString("en-IN")}</td>
                    <td className="p-3.5 text-right whitespace-nowrap">
                      <button
                        onClick={() => recalcHealth.mutate(r.id)}
                        disabled={recalcHealth.isPending}
                        className="px-2.5 py-1 rounded-full border border-[var(--re-border)] hover:border-[#C8794B] text-[10px] font-semibold text-[#102B20] dark:text-[#F5F2E9] disabled:opacity-50"
                      >
                        Recalculate
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {modalOpen && (
        <div className="fixed inset-0 z-50 bg-[#102B20]/55 flex items-center justify-center p-4">
          <div className="bg-[#FAF8F2] dark:bg-[#162E23] border border-[var(--re-border)] rounded-2xl w-full max-w-lg p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="font-editorial text-2xl font-semibold">Register Road Corridor</h2>
              <button onClick={() => setModalOpen(false)}><X className="w-5 h-5" /></button>
            </div>
            <div className="grid grid-cols-2 gap-3 text-xs">
              <input placeholder="Road Code (e.g. RD-W12-099)" value={form.road_code} onChange={(e) => setForm({ ...form, road_code: e.target.value })} className="h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]" />
              <input placeholder="Road Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} className="h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]" />
              <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className="h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]">
                {["arterial", "sub_arterial", "collector", "local", "state_highway", "national_highway"].map((c) => <option key={c} value={c}>{humanize(c)}</option>)}
              </select>
              <select value={form.ward} onChange={(e) => setForm({ ...form, ward: e.target.value })} className="h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]">
                <option value="">Select Ward...</option>
                {wards?.map((w) => <option key={w.id} value={w.id}>W{w.ward_number} {w.name}</option>)}
              </select>
              <input placeholder="Length (km)" value={form.length_km} onChange={(e) => setForm({ ...form, length_km: e.target.value })} className="h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]" />
              <input placeholder="Daily Traffic" value={form.daily_traffic_estimate} onChange={(e) => setForm({ ...form, daily_traffic_estimate: e.target.value })} className="h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]" />
            </div>
            <label className="flex items-center gap-2 text-xs">
              <input type="checkbox" checked={form.near_critical_infra} onChange={(e) => setForm({ ...form, near_critical_infra: e.target.checked })} />
              Near critical infrastructure (hospital, school, fire station)
            </label>
            <div className="flex justify-end gap-2">
              <button onClick={() => setModalOpen(false)} className="px-4 py-2 rounded-full border border-[var(--re-border)] text-xs font-semibold">Cancel</button>
              <button onClick={() => createRoad.mutate()} disabled={!form.road_code || !form.name || !form.ward || createRoad.isPending} className="px-5 py-2 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold disabled:opacity-50">
                {createRoad.isPending ? "Saving..." : "Save Road"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
