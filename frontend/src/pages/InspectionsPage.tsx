import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Calendar, Plus, X } from "lucide-react";
import { Badge, LoadingSkeleton, SectionHeader } from "@/components/ui/Primitives";
import { api, extractList } from "@/services/api";
import type { Inspection, Road } from "@/types";
import { humanize } from "@/utilities/cn";

export const InspectionsPage: React.FC = () => {
  const qc = useQueryClient();
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState({
    road: "",
    scheduled_date: new Date().toISOString().slice(0, 10),
    weather_condition: "Clear / Dry",
    surface_observations: "",
  });

  const { data: inspections, isLoading } = useQuery({
    queryKey: ["inspections"],
    queryFn: async () => extractList<Inspection>((await api.get("/inspections/")).data),
  });

  const { data: roads } = useQuery({
    queryKey: ["roads-lite"],
    queryFn: async () => extractList<Road>((await api.get("/roads/")).data),
  });

  const createIns = useMutation({
    mutationFn: () => api.post("/inspections/", form),
    onSuccess: () => {
      setModalOpen(false);
      void qc.invalidateQueries({ queryKey: ["inspections"] });
    },
  });

  const advance = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) =>
      api.post(`/inspections/${id}/advance_status/`, { status }),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ["inspections"] }),
  });

  return (
    <div className="space-y-5">
      <SectionHeader
        eyebrow="Module 06 • Mobile-Ready Workflow"
        title="Field Inspection Studio"
        subtitle="Schedule corridor audits, assign field inspectors, log weather & surface notes, and verify AI detections."
        actions={
          <button
            onClick={() => setModalOpen(true)}
            className="px-4 py-2.5 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold inline-flex items-center gap-2"
          >
            <Plus className="w-4 h-4" /> Create Assignment
          </button>
        }
      />

      {isLoading ? (
        <LoadingSkeleton rows={5} />
      ) : (
        <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">
          {inspections?.map((ins) => (
            <div key={ins.id} className="re-card p-5 flex flex-col justify-between gap-4">
              <div className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-xs font-semibold text-[#C8794B]">{ins.reference_code}</span>
                  <Badge variant={ins.status === "closed" || ins.status === "verified" ? "low" : ins.status === "in_progress" ? "high" : "neutral"}>
                    {humanize(ins.status)}
                  </Badge>
                </div>
                <h3 className="font-editorial text-2xl font-semibold leading-tight text-[#102B20] dark:text-[#F5F2E9]">
                  {ins.road_name}
                </h3>
                <div className="text-[11px] text-[#6F766F] flex flex-wrap gap-3">
                  <span className="inline-flex items-center gap-1"><Calendar className="w-3.5 h-3.5" /> {ins.scheduled_date}</span>
                  <span>Ward: {ins.ward_name}</span>
                  <span>Inspector: {ins.inspector_name}</span>
                </div>
                <p className="text-xs text-[#5C635C] dark:text-[#A8B7A3] line-clamp-3">
                  {ins.surface_observations || "No observations recorded yet."}
                </p>
              </div>
              <div className="flex flex-wrap gap-1.5 pt-3 border-t border-[var(--re-border)]">
                {ins.status === "scheduled" && (
                  <button onClick={() => advance.mutate({ id: ins.id, status: "in_progress" })} className="px-3 py-1 rounded-full bg-[#102B20] text-[#F5F2E9] text-[11px] font-semibold">Start Audit</button>
                )}
                {ins.status === "in_progress" && (
                  <button onClick={() => advance.mutate({ id: ins.id, status: "submitted" })} className="px-3 py-1 rounded-full bg-[#C8794B] text-white text-[11px] font-semibold">Submit Evidence</button>
                )}
                {ins.status === "submitted" && (
                  <button onClick={() => advance.mutate({ id: ins.id, status: "verified" })} className="px-3 py-1 rounded-full bg-[#17392B] text-[#F5F2E9] text-[11px] font-semibold">Verify</button>
                )}
                {ins.status === "verified" && (
                  <button onClick={() => advance.mutate({ id: ins.id, status: "closed" })} className="px-3 py-1 rounded-full border border-[#17392B] text-[#17392B] text-[11px] font-semibold">Close</button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {modalOpen && (
        <div className="fixed inset-0 z-50 bg-[#102B20]/55 flex items-center justify-center p-4">
          <div className="bg-[#FAF8F2] dark:bg-[#162E23] border border-[var(--re-border)] rounded-2xl w-full max-w-md p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="font-editorial text-2xl font-semibold">New Field Inspection</h2>
              <button onClick={() => setModalOpen(false)}><X className="w-5 h-5" /></button>
            </div>
            <div className="space-y-3 text-xs">
              <select value={form.road} onChange={(e) => setForm({ ...form, road: e.target.value })} className="w-full h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]">
                <option value="">Select Road Corridor...</option>
                {roads?.map((r) => <option key={r.id} value={r.id}>{r.road_code} — {r.name}</option>)}
              </select>
              <input type="date" value={form.scheduled_date} onChange={(e) => setForm({ ...form, scheduled_date: e.target.value })} className="w-full h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]" />
              <input placeholder="Weather condition" value={form.weather_condition} onChange={(e) => setForm({ ...form, weather_condition: e.target.value })} className="w-full h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]" />
              <textarea rows={3} placeholder="Inspection instructions / observations..." value={form.surface_observations} onChange={(e) => setForm({ ...form, surface_observations: e.target.value })} className="w-full p-3 rounded-lg bg-white border border-[#D8D1C1]" />
            </div>
            <div className="flex justify-end gap-2">
              <button onClick={() => setModalOpen(false)} className="px-4 py-2 rounded-full border text-xs">Cancel</button>
              <button onClick={() => createIns.mutate()} disabled={!form.road} className="px-5 py-2 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold disabled:opacity-50">Assign</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
