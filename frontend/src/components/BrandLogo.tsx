import React from "react";

export const BrandLogo: React.FC<{ light?: boolean; compact?: boolean }> = ({ light = false, compact = false }) => {
  const primary = light ? "#F5F2E9" : "#102B20";
  const accent = "#C8794B";
  return (
    <div className="inline-flex items-center gap-2.5 select-none">
      <svg
        width="34"
        height="34"
        viewBox="0 0 36 36"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        className="shrink-0"
        aria-hidden="true"
      >
        <rect x="2" y="2" width="32" height="32" rx="9" fill={light ? "#17392B" : "#102B20"} stroke={accent} strokeOpacity="0.45" />
        {/* Stylized aperture eye + road perspective lines */}
        <path
          d="M7.5 18C10.5 12.2 14.3 9.8 18 9.8C21.7 9.8 25.5 12.2 28.5 18C25.5 23.8 21.7 26.2 18 26.2C14.3 26.2 10.5 23.8 7.5 18Z"
          stroke="#F5F2E9"
          strokeWidth="1.6"
        />
        <path d="M13 24.5L16.7 13.5M23 24.5L19.3 13.5" stroke="#A8B7A3" strokeWidth="1.3" strokeLinecap="round" />
        <circle cx="18" cy="18" r="2.9" fill={accent} />
      </svg>
      {!compact && (
        <div className="leading-none">
          <div className="font-editorial text-[22px] font-semibold tracking-tight" style={{ color: primary }}>
            Road<span style={{ color: accent }}>Eye</span>
          </div>
          <div className="text-[9px] uppercase tracking-[0.2em] mt-0.5" style={{ color: light ? "#A8B7A3" : "#5C635C" }}>
            Infrastructure AI
          </div>
        </div>
      )}
    </div>
  );
};
