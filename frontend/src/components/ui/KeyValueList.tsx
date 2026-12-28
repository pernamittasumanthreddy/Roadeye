import React from "react";

export const KeyValueList: React.FC<{
  items: { label: string; value: React.ReactNode }[];
  columns?: 2 | 3;
}> = ({ items, columns = 2 }) => (
  <dl className={`grid gap-3 text-xs ${columns === 3 ? "sm:grid-cols-3" : "sm:grid-cols-2"}`}>
    {items.map((item) => (
      <div key={item.label} className="p-2.5 rounded-lg bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)]">
        <dt className="text-[10px] uppercase tracking-wider text-[#6F766F]">{item.label}</dt>
        <dd className="font-semibold text-[#102B20] dark:text-[#F5F2E9] mt-0.5">{item.value}</dd>
      </div>
    ))}
  </dl>
);
