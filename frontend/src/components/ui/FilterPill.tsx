import React from "react";
import { cn } from "@/utilities/cn";

export const FilterPill: React.FC<{
  active: boolean;
  label: string;
  count?: number;
  onClick: () => void;
}> = ({ active, label, count, onClick }) => (
  <button
    type="button"
    onClick={onClick}
    aria-pressed={active}
    className={cn(
      "inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-semibold border transition-colors",
      active
        ? "bg-[#102B20] text-[#F5F2E9] border-[#102B20]"
        : "bg-white dark:bg-[#162E23] text-[#272B27] dark:text-[#D7DFD3] border-[var(--re-border)] hover:border-[#C8794B]"
    )}
  >
    <span>{label}</span>
    {typeof count === "number" && (
      <span
        className={cn(
          "px-1.5 py-0.2 rounded-full text-[10px]",
          active ? "bg-[#C8794B] text-white" : "bg-[#EAE5D8] dark:bg-[#102B20] text-[#102B20] dark:text-[#A8B7A3]"
        )}
      >
        {count}
      </span>
    )}
  </button>
);
