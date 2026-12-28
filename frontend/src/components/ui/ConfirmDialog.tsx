import React from "react";
import { X } from "lucide-react";

export const ConfirmDialog: React.FC<{
  open: boolean;
  title: string;
  description: string;
  confirmLabel?: string;
  onConfirm: () => void;
  onCancel: () => void;
}> = ({ open, title, description, confirmLabel = "Confirm", onConfirm, onCancel }) => {
  if (!open) return null;
  return (
    <div role="dialog" aria-modal="true" aria-labelledby="confirm-title" className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#102B20]/55">
      <div className="bg-[#FAF8F2] dark:bg-[#162E23] border border-[var(--re-border)] rounded-2xl w-full max-w-sm p-6 space-y-4 shadow-2xl">
        <div className="flex items-start justify-between gap-2">
          <h2 id="confirm-title" className="font-editorial text-2xl font-semibold text-[#102B20] dark:text-[#F5F2E9]">
            {title}
          </h2>
          <button onClick={onCancel} aria-label="Close dialog"><X className="w-4 h-4" /></button>
        </div>
        <p className="text-xs text-[#5C635C] dark:text-[#A8B7A3] leading-relaxed">{description}</p>
        <div className="flex justify-end gap-2 pt-2">
          <button onClick={onCancel} className="px-4 py-2 rounded-full border border-[var(--re-border)] text-xs font-semibold">
            Cancel
          </button>
          <button onClick={onConfirm} className="px-4 py-2 rounded-full bg-[#A64B2A] hover:bg-[#8E3516] text-white text-xs font-semibold">
            {confirmLabel}
          </button>
        </div>
      </div>
    </div>
  );
};
