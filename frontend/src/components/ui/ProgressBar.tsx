import React from "react";
import { healthColorHex } from "@/utilities/chartTheme";

export const ProgressBar: React.FC<{
  value: number;
  max?: number;
  label: string;
  showValue?: boolean;
}> = ({ value, max = 100, label, showValue = true }) => {
  const pct = Math.max(0, Math.min(100, max > 0 ? (value / max) * 100 : 0));
  return (
    <div className="w-full space-y-1">
      <div className="flex items-center justify-between text-[11px]">
        <span className="text-[#5C635C] dark:text-[#A8B7A3]">{label}</span>
        {showValue && <span className="font-semibold text-[#102B20] dark:text-[#F5F2E9]">{pct.toFixed(0)}%</span>}
      </div>
      <div
        role="progressbar"
        aria-label={label}
        aria-valuenow={Math.round(pct)}
        aria-valuemin={0}
        aria-valuemax={100}
        className="w-full h-2 rounded-full bg-[#E3DDD0] dark:bg-[#102B20] overflow-hidden"
      >
        <div
          className="h-full rounded-full transition-all duration-300"
          style={{ width: `${pct}%`, backgroundColor: healthColorHex(pct) }}
        />
      </div>
    </div>
  );
};
