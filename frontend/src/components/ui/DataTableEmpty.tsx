import React from "react";

export const DataTableEmpty: React.FC<{ colSpan: number; message?: string }> = ({
  colSpan,
  message = "No matching records found for the active filters.",
}) => (
  <tr>
    <td colSpan={colSpan} className="py-10 text-center text-xs text-[#5C635C] dark:text-[#A8B7A3]">
      {message}
    </td>
  </tr>
);
