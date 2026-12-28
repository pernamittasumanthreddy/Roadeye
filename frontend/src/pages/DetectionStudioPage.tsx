import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { motion } from "framer-motion";
import {
  CheckCircle2,
  Download,
  FileSpreadsheet,
  Info,
  ScanEye,
  Upload,
  XCircle,
} from "lucide-react";
import { Badge, LoadingSkeleton, SectionHeader, severityVariant } from "@/components/ui/Primitives";
import { QualityDiagnosticsCard } from "@/components/ui/QualityDiagnosticsCard";
import { api, downloadAuthedFile, extractList, mediaUrl } from "@/services/api";
import type { DetectionJob, Road } from "@/types";
import { humanize } from "@/utilities/cn";

export const DetectionStudioPage: React.FC = () => {
  const qc = useQueryClient();
  const [title, setTitle] = useState("Corridor Field Scan");
  const [roadId, setRoadId] = useState("");
  const [confidence, setConfidence] = useState(0.3);
  const [files, setFiles] = useState<File[]>([]);
  const [videoFile, setVideoFile] = useState<File | null>(null);
  const [selectedJob, setSelectedJob] = useState<DetectionJob | null>(null);
  const [compareSlider, setCompareSlider] = useState(55);
  const [viewMode, setViewMode] = useState<"compare" | "annotated" | "enhanced">("compare");

  const { data: roads } = useQuery({
    queryKey: ["roads-lite"],
    queryFn: async () => extractList<Road>((await api.get("/roads/")).data),
  });

  const { data: jobs, isLoading } = useQuery({
    queryKey: ["detection-jobs"],
    queryFn: async () => extractList<DetectionJob>((await api.get("/detection/jobs/")).data),
  });

  const activeJob = selectedJob || jobs?.[0] || null;
  const activeImage = activeJob?.images?.[0] || null;

  const analyzeMutation = useMutation({
    mutationFn: async () => {
      const fd = new FormData();
      fd.append("title", title);
      if (roadId) fd.append("road", roadId);
      fd.append("confidence_threshold", String(confidence));
      if (videoFile) {
        fd.append("video", videoFile);
      } else {
        files.forEach((f) => fd.append("images", f));
      }
      const res = await api.post<DetectionJob>("/detection/analyze/", fd, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      return res.data;
    },
    onSuccess: (job) => {
      setSelectedJob(job);
      setFiles([]);
      setVideoFile(null);
      void qc.invalidateQueries({ queryKey: ["detection-jobs"] });
      void qc.invalidateQueries({ queryKey: ["dashboard-overview"] });
    },
  });

  const verifyMutation = useMutation({
    mutationFn: async ({ id, status }: { id: string; status: string }) =>
      api.post(`/detection/detections/${id}/verify/`, { verification_status: status }),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["detection-jobs"] });
    },
  });

  return (
    <div className="space-y-6">
      <SectionHeader
        eyebrow="Module 02 • Computer Vision"
        title="Damage Detection Studio"
        subtitle="Upload road photos, multi-image batches, or inspection videos. Runs local OpenCV baseline detection (with modular YOLO weight support) and outputs real bounding boxes & severity breakdowns."
      />

      <div className="grid lg:grid-cols-12 gap-5">
        {/* Upload & Configuration Panel */}
        <div className="lg:col-span-4 re-card p-5 space-y-4 h-fit">
          <div className="flex items-center justify-between">
            <h2 className="font-editorial text-2xl font-semibold">New Analysis Run</h2>
            <Badge variant="copper">Local Engine</Badge>
          </div>
          <div className="p-3 rounded-xl bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)] text-[11px] flex gap-2">
            <Info className="w-4 h-4 text-[#C8794B] shrink-0 mt-0.5" />
            <span>
              <strong>Transparency:</strong> Active engine runs <code>opencv_cv_baseline</code>. Image dimensions are
              estimated unless field-verified.
            </span>
          </div>

          <div className="space-y-3 text-xs">
            <div>
              <label className="font-semibold block mb-1">Job Title</label>
              <input value={title} onChange={(e) => setTitle(e.target.value)} className="w-full h-9 px-3 rounded-lg bg-white dark:bg-[#102B20] border border-[var(--re-border)]" />
            </div>
            <div>
              <label className="font-semibold block mb-1">Link Road Corridor (optional)</label>
              <select value={roadId} onChange={(e) => setRoadId(e.target.value)} className="w-full h-9 px-3 rounded-lg bg-white dark:bg-[#102B20] border border-[var(--re-border)]">
                <option value="">Unassigned / Ad-hoc scan</option>
                {roads?.map((r) => (
                  <option key={r.id} value={r.id}>{r.road_code} — {r.name}</option>
                ))}
              </select>
            </div>
            <div>
              <div className="flex justify-between mb-1">
                <label className="font-semibold">Confidence Threshold</label>
                <span className="font-mono text-[#C8794B]">{Math.round(confidence * 100)}%</span>
              </div>
              <input type="range" min={0.15} max={0.85} step={0.05} value={confidence} onChange={(e) => setConfidence(Number(e.target.value))} className="w-full accent-[#C8794B]" />
            </div>

            <label className="flex flex-col items-center justify-center border-2 border-dashed border-[#CFC8B6] rounded-xl p-5 cursor-pointer hover:border-[#C8794B] bg-[#FAF8F2] dark:bg-[#102B20]/60 transition-colors">
              <Upload className="w-6 h-6 text-[#C8794B]" />
              <span className="font-semibold mt-1.5 text-center">
                {videoFile ? `Video: ${videoFile.name}` : files.length > 0 ? `${files.length} image(s) queued` : "Drop images or click to upload"}
              </span>
              <span className="text-[10px] text-[#6F766F] mt-0.5">JPG, PNG, WEBP (batch up to 12) or MP4/AVI/MOV</span>
              <input
                type="file"
                multiple
                accept="image/*,video/*"
                className="hidden"
                onChange={(e) => {
                  const chosen = Array.from(e.target.files || []);
                  const vid = chosen.find((f) => f.type.startsWith("video/"));
                  if (vid) {
                    setVideoFile(vid);
                    setFiles([]);
                  } else {
                    setVideoFile(null);
                    setFiles(chosen);
                  }
                }}
              />
            </label>

            <button
              onClick={() => analyzeMutation.mutate()}
              disabled={(files.length === 0 && !videoFile) || analyzeMutation.isPending}
              className="w-full h-11 rounded-full bg-[#102B20] hover:bg-[#17392B] text-[#F5F2E9] text-xs font-semibold inline-flex items-center justify-center gap-2 disabled:opacity-50 transition-colors"
            >
              <ScanEye className={`w-4 h-4 ${analyzeMutation.isPending ? "animate-spin" : ""}`} />
              {analyzeMutation.isPending ? "Analyzing Pavement Frames..." : "Run Local Detection"}
            </button>
            {analyzeMutation.isError && (
              <div className="text-[11px] text-[#A64B2A] bg-[#A64B2A]/10 p-2.5 rounded-lg">
                Analysis failed. Verify image format and file size limits.
              </div>
            )}
          </div>

          <div className="pt-4 border-t border-[var(--re-border)]">
            <div className="text-[11px] font-semibold uppercase tracking-wider text-[#6F766F] mb-2">Detection History</div>
            {isLoading ? (
              <LoadingSkeleton rows={3} />
            ) : (
              <div className="space-y-1.5 max-h-64 overflow-y-auto pr-1">
                {jobs?.map((j) => (
                  <button
                    key={j.id}
                    onClick={() => setSelectedJob(j)}
                    className={`w-full text-left p-2.5 rounded-xl border text-xs transition-colors ${
                      activeJob?.id === j.id
                        ? "bg-[#102B20] text-[#F5F2E9] border-[#102B20]"
                        : "bg-white dark:bg-[#102B20]/40 border-[var(--re-border)] hover:border-[#C8794B]"
                    }`}
                  >
                    <div className="font-semibold truncate">{j.title}</div>
                    <div className="text-[10px] opacity-80 flex justify-between mt-0.5">
                      <span>{j.total_defects} defect(s)</span>
                      <span>{j.engine_mode}</span>
                    </div>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Visual Inspector & Bounding-Box Viewer */}
        <div className="lg:col-span-8 space-y-5">
          {activeJob && activeImage ? (
            <>
              <div className="re-card p-5 space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex items-center gap-2">
                      <h2 className="font-editorial text-2xl font-semibold">{activeJob.title}</h2>
                      <Badge variant="sage">{activeJob.engine_mode}</Badge>
                      {activeImage.is_duplicate_flag && <Badge variant="high">Possible Duplicate</Badge>}
                    </div>
                    <p className="text-xs text-[#5C635C] mt-0.5">
                      {activeJob.model_name} • {activeImage.image_width}×{activeImage.image_height}px • Quality{" "}
                      {activeImage.quality_report?.quality_score ?? "—"}/100
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={() => downloadAuthedFile(`/detection/jobs/${activeJob.id}/export_pdf/`, `roadeye_${activeJob.id.slice(0, 8)}.pdf`)}
                      className="px-3 py-1.5 rounded-full border border-[var(--re-border)] text-xs font-semibold inline-flex items-center gap-1.5 hover:border-[#C8794B]"
                    >
                      <Download className="w-3.5 h-3.5" /> PDF
                    </button>
                    <button
                      onClick={() => downloadAuthedFile(`/detection/jobs/${activeJob.id}/export_csv/`, `roadeye_${activeJob.id.slice(0, 8)}.csv`)}
                      className="px-3 py-1.5 rounded-full border border-[var(--re-border)] text-xs font-semibold inline-flex items-center gap-1.5 hover:border-[#C8794B]"
                    >
                      <FileSpreadsheet className="w-3.5 h-3.5" /> CSV
                    </button>
                  </div>
                </div>

                {/* Comparison Mode Tabs */}
                <div className="flex items-center gap-2 text-xs">
                  {(["compare", "annotated", "enhanced"] as const).map((m) => (
                    <button
                      key={m}
                      onClick={() => setViewMode(m)}
                      className={`px-3 py-1 rounded-full font-medium capitalize ${
                        viewMode === m ? "bg-[#102B20] text-[#F5F2E9]" : "bg-[#EAE5D8] text-[#272B27]"
                      }`}
                    >
                      {m === "compare" ? "Original vs Annotated" : m}
                    </button>
                  ))}
                </div>

                {/* Image Comparison Surface */}
                <div className="relative rounded-xl overflow-hidden bg-[#102B20] border border-[#244536] select-none">
                  {viewMode === "compare" && activeImage.annotated_image ? (
                    <div className="relative aspect-[16/10] w-full">
                      <img
                        src={mediaUrl(activeImage.original_image)}
                        alt="Original road capture"
                        className="absolute inset-0 w-full h-full object-contain"
                      />
                      <div
                        className="absolute inset-0 overflow-hidden"
                        style={{ clipPath: `inset(0 ${100 - compareSlider}% 0 0)` }}
                      >
                        <img
                          src={mediaUrl(activeImage.annotated_image)}
                          alt="Detected bounding boxes"
                          className="absolute inset-0 w-full h-full object-contain"
                        />
                      </div>
                      <div
                        className="absolute top-0 bottom-0 w-0.5 bg-[#C8794B] shadow-lg pointer-events-none"
                        style={{ left: `${compareSlider}%` }}
                      />
                      <input
                        type="range"
                        min={0}
                        max={100}
                        value={compareSlider}
                        onChange={(e) => setCompareSlider(Number(e.target.value))}
                        className="absolute bottom-3 left-1/2 -translate-x-1/2 w-56 accent-[#C8794B] z-10"
                        aria-label="Compare original and annotated image"
                      />
                    </div>
                  ) : (
                    <img
                      src={mediaUrl(viewMode === "enhanced" ? activeImage.enhanced_image || activeImage.original_image : activeImage.annotated_image || activeImage.original_image)}
                      alt={viewMode}
                      className="w-full max-h-[520px] object-contain mx-auto"
                    />
                  )}
                </div>

                {/* Quality Diagnostics Panel */}
                <QualityDiagnosticsCard
                  report={activeImage.quality_report}
                  perceptualHash={activeImage.perceptual_hash}
                  isDuplicate={activeImage.is_duplicate_flag}
                />

                {/* Detection Breakdown Table */}
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead className="border-b border-[var(--re-border)] text-left text-[#6F766F]">
                      <tr>
                        <th className="py-2 pr-2">#</th>
                        <th className="py-2 pr-2">Class</th>
                        <th className="py-2 pr-2">Confidence</th>
                        <th className="py-2 pr-2">Severity</th>
                        <th className="py-2 pr-2">Est. Area</th>
                        <th className="py-2 pr-2">Verification</th>
                        <th className="py-2 text-right">Actions</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[var(--re-border)]">
                      {activeImage.detections.map((d, i) => (
                        <motion.tr key={d.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.04 }}>
                          <td className="py-2.5 pr-2 font-mono">{i + 1}</td>
                          <td className="py-2.5 pr-2 font-semibold">{d.category_name}</td>
                          <td className="py-2.5 pr-2">{Math.round(d.confidence * 100)}%</td>
                          <td className="py-2.5 pr-2">
                            <Badge variant={severityVariant(d.severity?.level)}>
                              {humanize(d.severity?.level)} ({Math.round(d.severity?.score || 0)})
                            </Badge>
                          </td>
                          <td className="py-2.5 pr-2">
                            {d.estimated_area_sqm.toFixed(2)} sqm{" "}
                            <span className="text-[10px] text-[#6F766F]">({d.measurement_source === "field_verified" ? "ver." : "est."})</span>
                          </td>
                          <td className="py-2.5 pr-2">
                            <Badge variant={d.verification_status === "confirmed" ? "low" : d.verification_status === "rejected" ? "neutral" : "high"}>
                              {humanize(d.verification_status)}
                            </Badge>
                          </td>
                          <td className="py-2.5 text-right whitespace-nowrap space-x-1">
                            <button
                              onClick={() => verifyMutation.mutate({ id: d.id, status: "confirmed" })}
                              className="p-1 rounded-lg hover:bg-[#A8B7A3]/30 text-[#17392B]"
                              title="Confirm detection"
                            >
                              <CheckCircle2 className="w-4 h-4" />
                            </button>
                            <button
                              onClick={() => verifyMutation.mutate({ id: d.id, status: "rejected" })}
                              className="p-1 rounded-lg hover:bg-[#A64B2A]/20 text-[#A64B2A]"
                              title="Mark false positive"
                            >
                              <XCircle className="w-4 h-4" />
                            </button>
                          </td>
                        </motion.tr>
                      ))}
                      {activeImage.detections.length === 0 && (
                        <tr>
                          <td colSpan={7} className="py-6 text-center text-[#5C635C]">
                            No defects exceeded the configured confidence threshold.
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          ) : (
            <div className="re-card p-12 text-center text-sm text-[#5C635C]">
              Upload a road inspection photo or select a job from history to inspect bounding boxes.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
