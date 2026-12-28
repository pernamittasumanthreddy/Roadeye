import React from "react";
import { CheckCircle2, Circle } from "lucide-react";

export interface TimelineStep {
  key: string;
  label: string;
  done: boolean;
  active?: boolean;
  meta?: string;
}

export const StatusTimeline: React.FC<{ steps: TimelineStep[] }> = ({ steps }) => (
  <ol className="space-y-3" aria-label="Workflow status timeline">
    {steps.map((step, idx) => (
      <li key={step.key} className="flex items-start gap-3">
        <div className="flex flex-col items-center">
          {step.done ? (
            <CheckCircle2 className="w-4 h-4 text-[#17392B] shrink-0" />
          ) : (
            <Circle
              className={`w-4 h-4 shrink-0 ${step.active ? "text-[#C8794B] fill-[#C8794B]/20" : "text-[#A8B7A3]"}`}
            />
          )}
          {idx < steps.length - 1 && (
            <div className={`w-px h-5 mt-1 ${step.done ? "bg-[#17392B]/40" : "bg-[#D8D1C1]"}`} />
          )}
        </div>
        <div className="leading-tight -mt-0.5">
          <div
            className={`text-xs font-semibold ${
              step.active ? "text-[#C8794B]" : step.done ? "text-[#102B20] dark:text-[#F5F2E9]" : "text-[#6F766F]"
            }`}
          >
            {step.label}
          </div>
          {step.meta && <div className="text-[11px] text-[#6F766F] mt-0.5">{step.meta}</div>}
        </div>
      </li>
    ))}
  </ol>
);
