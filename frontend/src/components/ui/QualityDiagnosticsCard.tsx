import React from "react";
import { AlertCircle, CheckCircle2, Gauge } from "lucide-react";
import { Badge } from "@/components/ui/Primitives";

interface QualityReport {
  width?: number;
  height?: number;
  quality_score?: number;
  brightness_mean?: number;
  sharpness_laplacian?: number;
  glare_ratio?: number;
  warnings?: string[];
}

export const QualityDiagnosticsCard: React.FC<{
  report?: QualityReport;
  perceptualHash?: string;
  isDuplicate?: boolean;
}> = ({ report, perceptualHash, isDuplicate }) => {
  if (!report) return null;
  const score = report.quality_score ?? 0;
  const warnings = report.warnings || [];
  return (
    <div className="re-surface p-4 space-y-3 text-xs">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="inline-flex items-center gap-2 font-semibold text-[#102B20] dark:text-[#F5F2E9]">
          <Gauge className="w-4 h-4 text-[#C8794B]" />
          Frame Quality Diagnostics
        </div>
        <div className="flex items-center gap-2">
          <Badge variant={score >= 80 ? "low" : score >= 60 ? "medium" : "high"}>
            Score {Math.round(score)}/100
          </Badge>
          {isDuplicate && <Badge variant="critical">Duplicate Match</Badge>}
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px]">
        <div className="p-2 rounded-lg bg-white dark:bg-[#102B20] border border-[var(--re-border)]">
          <div className="text-[#6F766F]">Resolution</div>
          <div className="font-semibold">{report.width ?? "—"}×{report.height ?? "—"}</div>
        </div>
        <div className="p-2 rounded-lg bg-white dark:bg-[#102B20] border border-[var(--re-border)]">
          <div className="text-[#6F766F]">Brightness</div>
          <div className="font-semibold">{report.brightness_mean ?? "—"}</div>
        </div>
        <div className="p-2 rounded-lg bg-white dark:bg-[#102B20] border border-[var(--re-border)]">
          <div className="text-[#6F766F]">Sharpness</div>
          <div className="font-semibold">{report.sharpness_laplacian ?? "—"}</div>
        </div>
        <div className="p-2 rounded-lg bg-white dark:bg-[#102B20] border border-[var(--re-border)]">
          <div className="text-[#6F766F]">dHash</div>
          <div className="font-mono text-[10px] truncate">{perceptualHash || "—"}</div>
        </div>
      </div>

      {warnings.length > 0 ? (
        <ul className="space-y-1 text-[11px] text-[#934D24]">
          {warnings.map((w) => (
            <li key={w} className="flex items-start gap-1.5">
              <AlertCircle className="w-3.5 h-3.5 shrink-0 mt-0.5" />
              <span>{w}</span>
            </li>
          ))}
        </ul>
      ) : (
        <div className="flex items-center gap-1.5 text-[11px] text-[#17392B] dark:text-[#A8B7A3]">
          <CheckCircle2 className="w-3.5 h-3.5" /> Optimal exposure and focus for local defect detection.
        </div>
      )}
    </div>
  );
};
