import React from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { ExternalLink, Star } from "lucide-react";
import { Badge, LoadingSkeleton, SectionHeader } from "@/components/ui/Primitives";
import { api, extractList } from "@/services/api";
import type { PublicComplaint } from "@/types";
import { humanize } from "@/utilities/cn";

export const ComplaintsPage: React.FC = () => {
  const qc = useQueryClient();
  const { data: complaints, isLoading } = useQuery({
    queryKey: ["complaints"],
    queryFn: async () => extractList<PublicComplaint>((await api.get("/complaints/")).data),
  });

  const updateStatus = useMutation({
    mutationFn: ({ id, status, note }: { id: string; status: string; note: string }) =>
      api.post(`/complaints/${id}/update_status/`, { status, public_response_note: note }),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ["complaints"] }),
  });

  return (
    <div className="space-y-5">
      <SectionHeader
        eyebrow="Module 09"
        title="Complaint Management"
        subtitle="Triage citizen-submitted hazards, review duplicate matches, update public statuses, and monitor post-repair feedback."
        actions={
          <Link to="/report" className="px-4 py-2 rounded-full bg-[#C8794B] text-white text-xs font-semibold inline-flex items-center gap-1.5">
            Open Public Form <ExternalLink className="w-3.5 h-3.5" />
          </Link>
        }
      />

      {isLoading ? (
        <LoadingSkeleton rows={5} />
      ) : (
        <div className="space-y-3">
          {complaints?.map((c) => (
            <div key={c.id} className="re-card p-5 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-mono text-xs font-bold text-[#C8794B]">{c.tracking_number}</span>
                    <Badge variant={c.status === "resolved" || c.status === "closed" ? "low" : "high"}>{humanize(c.status)}</Badge>
                    {c.duplicate_tracking && <Badge variant="critical">Duplicate of {c.duplicate_tracking}</Badge>}
                  </div>
                  <h3 className="font-editorial text-2xl font-semibold mt-1">{c.title}</h3>
                  <div className="text-xs text-[#6F766F]">
                    By {c.reporter_name} • {c.category_label} • Ward: {c.ward_name || "Unassigned"} • Landmark: {c.landmark || "—"}
                  </div>
                </div>
                {c.feedback_rating && (
                  <div className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-[#A8B7A3]/25 text-xs font-semibold text-[#17392B]">
                    <Star className="w-3.5 h-3.5 fill-[#C8794B] text-[#C8794B]" /> {c.feedback_rating}/5
                  </div>
                )}
              </div>
              <p className="text-xs text-[#525A52] dark:text-[#A8B7A3]">{c.description}</p>
              <div className="flex flex-wrap gap-2 pt-2 border-t border-[var(--re-border)]">
                {["under_review", "assigned", "in_progress", "resolved", "closed"].map((st) => (
                  <button
                    key={st}
                    onClick={() =>
                      updateStatus.mutate({
                        id: c.id,
                        status: st,
                        note: `Status updated to ${humanize(st)} by municipal desk.`,
                      })
                    }
                    className={`px-3 py-1 rounded-full text-[11px] font-semibold border transition-colors ${
                      c.status === st
                        ? "bg-[#102B20] text-[#F5F2E9] border-[#102B20]"
                        : "border-[var(--re-border)] hover:border-[#C8794B]"
                    }`}
                  >
                    {humanize(st)}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
