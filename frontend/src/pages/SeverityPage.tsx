import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, Info } from "lucide-react";
import { Badge, LoadingSkeleton, SectionHeader, severityVariant } from "@/components/ui/Primitives";
import { api, extractList } from "@/services/api";
import { humanize } from "@/utilities/cn";

export const SeverityPage: React.FC = () => {
  const qc = useQueryClient();
  const [level, setLevel] = useState("");
  const [editingId, setEditingId] = useState<string | null>(null);
  const [verifiedArea, setVerifiedArea] = useState("");
  const [verifiedDepth, setVerifiedDepth] = useState("");

  const { data: items, isLoading } = useQuery({
    queryKey: ["severity-assessments", level],
    queryFn: async () =>
      extractList<any>((await api.get("/severity-assessments/", { params: { level: level || undefined } })).data),
  });

  const verifyMutation = useMutation({
    mutationFn: async (detectionId: string) =>
      api.post(`/detection/detections/${detectionId}/verify/`, {
        verification_status: "adjusted",
        verified_area_sqm: verifiedArea,
        verified_depth_cm: verifiedDepth || undefined,
        notes: "Field-verified measurement recorded from Severity Engine.",
      }),
    onSuccess: () => {
      setEditingId(null);
      setVerifiedArea("");
      setVerifiedDepth("");
      void qc.invalidateQueries({ queryKey: ["severity-assessments"] });
      void qc.invalidateQueries({ queryKey: ["dashboard-overview"] });
    },
  });

  return (
    <div className="space-y-5">
      <SectionHeader
        eyebrow="Module 03"
        title="Damage Severity Assessment"
        subtitle="Transparent multi-factor scoring separating image-estimated dimensions from field-verified civil engineering measurements."
        actions={
          <select
            value={level}
            onChange={(e) => setLevel(e.target.value)}
            className="h-9 px-3 rounded-full bg-white dark:bg-[#162E23] border border-[var(--re-border)] text-xs font-medium"
          >
            <option value="">All Severities</option>
            {["critical", "high", "medium", "low"].map((l) => (
              <option key={l} value={l}>{humanize(l)}</option>
            ))}
          </select>
        }
      />

      <div className="re-surface p-4 flex items-center gap-3 text-xs text-[#525A52] dark:text-[#A8B7A3]">
        <Info className="w-4 h-4 text-[#C8794B] shrink-0" />
        <span>
          Formula weights: Defect Type (34 pts) + Damaged Area (28 pts) + Road Importance (16 pts) + Confidence (12 pts)
          + Recurrence History (10 pts).
        </span>
      </div>

      {isLoading ? (
        <LoadingSkeleton rows={6} />
      ) : (
        <div className="grid md:grid-cols-2 gap-4">
          {items?.map((s: any) => (
            <div key={s.id} className="re-card p-5 space-y-3">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="font-semibold text-sm text-[#102B20] dark:text-[#F5F2E9]">{s.category_name}</h3>
                    <Badge variant={severityVariant(s.level)}>
                      {humanize(s.level)} • {s.score.toFixed(1)}
                    </Badge>
                  </div>
                  <div className="text-[11px] text-[#6F766F] mt-0.5">{s.road_code} — {s.road_name || "Unassigned"}</div>
                </div>
                <Badge variant={s.is_field_verified ? "low" : "neutral"}>
                  {s.is_field_verified ? "Field-Verified" : "Image-Estimated"}
                </Badge>
              </div>

              <div className="grid grid-cols-5 gap-1.5 text-center text-[10px]">
                {[
                  { k: "Type", v: s.type_component },
                  { k: "Area", v: s.area_component },
                  { k: "Road", v: s.road_importance_component },
                  { k: "Conf", v: s.confidence_component },
                  { k: "Hist", v: s.history_component },
                ].map((b) => (
                  <div key={b.k} className="p-2 rounded-lg bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)]">
                    <div className="text-[#6F766F]">{b.k}</div>
                    <div className="font-bold text-[#102B20] dark:text-[#F5F2E9] mt-0.5">{Number(b.v).toFixed(1)}</div>
                  </div>
                ))}
              </div>

              <p className="text-[11px] text-[#5C635C] dark:text-[#A8B7A3] leading-relaxed">{s.explanation}</p>

              {editingId === s.detection ? (
                <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-[var(--re-border)]">
                  <input
                    type="number"
                    step="0.05"
                    placeholder="Verified area (sqm)"
                    value={verifiedArea}
                    onChange={(e) => setVerifiedArea(e.target.value)}
                    className="h-8 px-2.5 rounded-lg border border-[var(--re-border)] text-xs flex-1 min-w-[130px]"
                  />
                  <input
                    type="number"
                    step="0.5"
                    placeholder="Depth (cm)"
                    value={verifiedDepth}
                    onChange={(e) => setVerifiedDepth(e.target.value)}
                    className="h-8 px-2.5 rounded-lg border border-[var(--re-border)] text-xs w-24"
                  />
                  <button
                    onClick={() => verifyMutation.mutate(s.detection)}
                    disabled={!verifiedArea}
                    className="h-8 px-3 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold disabled:opacity-50"
                  >
                    Save
                  </button>
                  <button onClick={() => setEditingId(null)} className="text-xs text-[#6F766F]">Cancel</button>
                </div>
              ) : (
                <div className="flex items-center justify-between pt-2 border-t border-[var(--re-border)] text-[11px]">
                  <span>
                    Est: <strong>{Number(s.estimated_area_sqm).toFixed(2)} sqm</strong>
                    {s.verified_area_sqm != null && <> • Verified: <strong className="text-[#17392B]">{Number(s.verified_area_sqm).toFixed(2)} sqm</strong></>}
                  </span>
                  <button
                    onClick={() => {
                      setEditingId(s.detection);
                      setVerifiedArea(String(s.verified_area_sqm ?? s.estimated_area_sqm ?? ""));
                    }}
                    className="inline-flex items-center gap-1 font-semibold text-[#C8794B] hover:underline"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5" /> Record Field Measurement
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
