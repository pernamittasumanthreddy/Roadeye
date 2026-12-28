import React, { useEffect, useState } from "react";
import { cn } from "@/utilities/cn";

export const Badge: React.FC<{
  children: React.ReactNode;
  variant?: "critical" | "high" | "medium" | "low" | "forest" | "sage" | "copper" | "neutral";
  className?: string;
}> = ({ children, variant = "neutral", className }) => {
  const styles: Record<string, string> = {
    critical: "bg-[#A64B2A]/15 text-[#8E3516] border-[#A64B2A]/35",
    high: "bg-[#C8794B]/18 text-[#934D24] border-[#C8794B]/35",
    medium: "bg-[#B76D45]/12 text-[#7B4B2A] border-[#B76D45]/25",
    low: "bg-[#A8B7A3]/25 text-[#17392B] border-[#A8B7A3]/50",
    forest: "bg-[#102B20] text-[#F5F2E9] border-[#102B20]",
    sage: "bg-[#A8B7A3]/25 text-[#17392B] border-[#A8B7A3]/45",
    copper: "bg-[#C8794B] text-white border-[#C8794B]",
    neutral: "bg-[#EAE5D8] text-[#272B27] border-[#D8D1C1]",
  };
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-semibold tracking-wide border whitespace-nowrap",
        styles[variant],
        className
      )}
    >
      {children}
    </span>
  );
};

export function severityVariant(level?: string): "critical" | "high" | "medium" | "low" | "neutral" {
  switch ((level || "").toLowerCase()) {
    case "critical":
      return "critical";
    case "high":
      return "high";
    case "medium":
      return "medium";
    case "low":
      return "low";
    default:
      return "neutral";
  }
}

export const AnimatedNumber: React.FC<{ value: number; decimals?: number; prefix?: string; suffix?: string }> = ({
  value,
  decimals = 0,
  prefix = "",
  suffix = "",
}) => {
  const [display, setDisplay] = useState(0);
  useEffect(() => {
    const start = performance.now();
    const duration = 650;
    const target = Number.isFinite(value) ? value : 0;
    let raf = 0;
    const step = (now: number) => {
      const progress = Math.min(1, (now - start) / duration);
      const eased = 1 - Math.pow(1 - progress, 3);
      setDisplay(target * eased);
      if (progress < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [value]);

  return (
    <span>
      {prefix}
      {display.toLocaleString("en-IN", { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}
      {suffix}
    </span>
  );
};

export const SectionHeader: React.FC<{
  eyebrow?: string;
  title: string;
  subtitle?: string;
  actions?: React.ReactNode;
}> = ({ eyebrow, title, subtitle, actions }) => (
  <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-6">
    <div>
      {eyebrow && (
        <div className="text-[11px] font-semibold uppercase tracking-[0.22em] text-[#C8794B] mb-1.5">
          {eyebrow}
        </div>
      )}
      <h1 className="font-editorial text-3xl md:text-4xl font-semibold text-[#102B20] dark:text-[#F5F2E9] leading-tight">
        {title}
      </h1>
      {subtitle && <p className="text-sm text-[#5C635C] dark:text-[#A8B7A3] mt-1.5 max-w-2xl">{subtitle}</p>}
    </div>
    {actions && <div className="flex flex-wrap items-center gap-2.5">{actions}</div>}
  </div>
);

export const LoadingSkeleton: React.FC<{ rows?: number }> = ({ rows = 4 }) => (
  <div className="space-y-3 animate-pulse">
    {Array.from({ length: rows }).map((_, i) => (
      <div key={i} className="h-14 rounded-xl bg-[#E7E2D5] dark:bg-[#1E3B2E]" />
    ))}
  </div>
);

export const EmptyState: React.FC<{ title: string; message: string; action?: React.ReactNode }> = ({
  title,
  message,
  action,
}) => (
  <div className="re-surface p-10 text-center">
    <h3 className="font-editorial text-2xl text-[#102B20] dark:text-[#F5F2E9]">{title}</h3>
    <p className="text-sm text-[#5C635C] dark:text-[#A8B7A3] mt-1.5 max-w-md mx-auto">{message}</p>
    {action && <div className="mt-4">{action}</div>}
  </div>
);
