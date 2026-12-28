import React from "react";
import type { LucideIcon } from "lucide-react";

export const StatCard: React.FC<{
  label: string;
  value: string | number;
  sublabel?: string;
  icon?: LucideIcon;
  tone?: "light" | "dark";
}> = ({ label, value, sublabel, icon: Icon, tone = "light" }) => (
  <div className={tone === "dark" ? "re-card-dark p-4" : "re-card p-4"}>
    <div className="flex items-start justify-between gap-2">
      <span className={`text-[11px] font-medium ${tone === "dark" ? "text-[#A8B7A3]" : "text-[#5C635C]"}`}>
        {label}
      </span>
      {Icon && <Icon className="w-4 h-4 text-[#C8794B] shrink-0" />}
    </div>
    <div
      className={`font-editorial text-3xl font-semibold mt-2 ${
        tone === "dark" ? "text-[#F5F2E9]" : "text-[#102B20] dark:text-[#F5F2E9]"
      }`}
    >
      {value}
    </div>
    {sublabel && (
      <div className={`text-[11px] mt-1 ${tone === "dark" ? "text-[#C7D1C4]" : "text-[#6F766F]"}`}>{sublabel}</div>
    )}
  </div>
);
