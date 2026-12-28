import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Wrench, X } from "lucide-react";
import { Badge, LoadingSkeleton, SectionHeader, severityVariant } from "@/components/ui/Primitives";
import { api, extractList } from "@/services/api";
import type { Contractor, Road, WorkOrder } from "@/types";
import { formatINR, humanize } from "@/utilities/cn";

const NEXT_STAGE: Record<string, string> = {
  reported: "verified",
  ai_analyzed: "verified",
  verified: "approved",
  approved: "assigned",
  assigned: "in_progress",
  in_progress: "qa_review",
  qa_review: "closed",
};

export const MaintenancePage: React.FC = () => {
  const qc = useQueryClient();
  const [statusFilter, setStatusFilter] = useState("");
  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState({ title: "", road: "", contractor: "", estimated_cost_inr: "150000" });

  const { data: orders, isLoading } = useQuery({
    queryKey: ["work-orders", statusFilter],
    queryFn: async () =>
      extractList<WorkOrder>((await api.get("/work-orders/", { params: { status: statusFilter || undefined } })).data),
  });
  const { data: roads } = useQuery({ queryKey: ["roads-lite"], queryFn: async () => extractList<Road>((await api.get("/roads/")).data) });
  const { data: contractors } = useQuery({ queryKey: ["contractors"], queryFn: async () => extractList<Contractor>((await api.get("/contractors/")).data) });

  const createWO = useMutation({
    mutationFn: () => api.post("/work-orders/", { ...form, contractor: form.contractor || null, estimated_cost_inr: Number(form.estimated_cost_inr) }),
    onSuccess: () => {
      setModalOpen(false);
      void qc.invalidateQueries({ queryKey: ["work-orders"] });
      void qc.invalidateQueries({ queryKey: ["dashboard-overview"] });
    },
  });

  const transition = useMutation({
    mutationFn: ({ id, status }: { id: string; status: string }) =>
      api.post(`/work-orders/${id}/transition/`, { status, note: `Advanced via Maintenance Console to ${status}.` }),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["work-orders"] });
      void qc.invalidateQueries({ queryKey: ["dashboard-overview"] });
    },
  });

  return (
    <div className="space-y-5">
      <SectionHeader
        eyebrow="Modules 07 & 08 • Explainable Priority"
        title="Maintenance & Repair Management"
        subtitle="End-to-end work-order execution from reported damage through approval, contractor dispatch, QA review, and closure."
        actions={
          <div className="flex gap-2">
            <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)} className="h-9 px-3 rounded-full bg-white border border-[var(--re-border)] text-xs">
              <option value="">All Stages</option>
              {["reported", "verified", "approved", "assigned", "in_progress", "qa_review", "closed"].map((s) => (
                <option key={s} value={s}>{humanize(s)}</option>
              ))}
            </select>
            <button onClick={() => setModalOpen(true)} className="px-4 py-2 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold inline-flex items-center gap-1.5">
              <Plus className="w-4 h-4" /> New Work Order
            </button>
          </div>
        }
      />

      {isLoading ? (
        <LoadingSkeleton rows={6} />
      ) : (
        <div className="space-y-3">
          {orders?.map((wo) => {
            const next = NEXT_STAGE[wo.status];
            return (
              <div key={wo.id} className="re-card p-5 space-y-3">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono text-xs font-bold text-[#C8794B]">{wo.order_number}</span>
                      <Badge variant={severityVariant(wo.priority_level)}>
                        Priority {wo.priority_score.toFixed(1)} • {humanize(wo.priority_level)}
                      </Badge>
                      <Badge variant={wo.status === "closed" ? "low" : "forest"}>{humanize(wo.status)}</Badge>
                    </div>
                    <h3 className="font-editorial text-2xl font-semibold text-[#102B20] dark:text-[#F5F2E9] mt-1">{wo.title}</h3>
                    <div className="text-xs text-[#6F766F] mt-0.5">
                      {wo.road_code} — {wo.road_name} • Contractor: <strong>{wo.contractor_name}</strong>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-[10px] uppercase tracking-wider text-[#6F766F]">Estimated Cost</div>
                    <div className="font-editorial text-2xl font-semibold text-[#102B20] dark:text-[#F5F2E9]">{formatINR(wo.estimated_cost_inr)}</div>
                    {wo.actual_cost_inr && <div className="text-[11px] text-[#17392B]">Actual: {formatINR(wo.actual_cost_inr)}</div>}
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)] text-[11px] text-[#525A52] dark:text-[#A8B7A3]">
                  <strong>Priority Rationale:</strong> {wo.priority_explanation}
                </div>

                <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-[var(--re-border)]">
                  <div className="flex flex-wrap gap-1.5">
                    {(wo.materials_required || []).map((m) => (
                      <span key={m} className="px-2 py-0.5 rounded bg-[#EAE5D8] dark:bg-[#17392B] text-[10px] font-medium">{m}</span>
                    ))}
                  </div>
                  {next && (
                    <button
                      onClick={() => transition.mutate({ id: wo.id, status: next })}
                      className="px-4 py-1.5 rounded-full bg-[#C8794B] hover:bg-[#B76D45] text-white text-xs font-semibold inline-flex items-center gap-1.5"
                    >
                      <Wrench className="w-3.5 h-3.5" /> Move to {humanize(next)}
                    </button>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      )}

      {modalOpen && (
        <div className="fixed inset-0 z-50 bg-[#102B20]/55 flex items-center justify-center p-4">
          <div className="bg-[#FAF8F2] dark:bg-[#162E23] border border-[var(--re-border)] rounded-2xl w-full max-w-md p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="font-editorial text-2xl font-semibold">Create Repair Work Order</h2>
              <button onClick={() => setModalOpen(false)}><X className="w-5 h-5" /></button>
            </div>
            <div className="space-y-3 text-xs">
              <input placeholder="Work order title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} className="w-full h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]" />
              <select value={form.road} onChange={(e) => setForm({ ...form, road: e.target.value })} className="w-full h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]">
                <option value="">Select Road...</option>
                {roads?.map((r) => <option key={r.id} value={r.id}>{r.road_code} — {r.name}</option>)}
              </select>
              <select value={form.contractor} onChange={(e) => setForm({ ...form, contractor: e.target.value })} className="w-full h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]">
                <option value="">Assign Contractor (optional)</option>
                {contractors?.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
              <input type="number" placeholder="Estimated Cost (INR)" value={form.estimated_cost_inr} onChange={(e) => setForm({ ...form, estimated_cost_inr: e.target.value })} className="w-full h-9 px-3 rounded-lg bg-white border border-[#D8D1C1]" />
            </div>
            <div className="flex justify-end gap-2">
              <button onClick={() => setModalOpen(false)} className="px-4 py-2 rounded-full border text-xs">Cancel</button>
              <button onClick={() => createWO.mutate()} disabled={!form.title || !form.road} className="px-5 py-2 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold disabled:opacity-50">Create</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
