import React from "react";
import { Info } from "lucide-react";

export const TransparencyBanner: React.FC<{
  title?: string;
  message: string;
}> = ({ title = "Transparency Notice", message }) => (
  <div
    role="note"
    className="re-surface p-3.5 flex items-start gap-2.5 text-xs text-[#525A52] dark:text-[#A8B7A3] border-l-4 border-l-[#C8794B]"
  >
    <Info className="w-4 h-4 text-[#C8794B] shrink-0 mt-0.5" />
    <div>
      <strong className="text-[#102B20] dark:text-[#F5F2E9]">{title}: </strong>
      {message}
    </div>
  </div>
);
