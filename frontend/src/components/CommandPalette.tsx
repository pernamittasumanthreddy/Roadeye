import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Brain,
  ClipboardCheck,
  LayoutDashboard,
  MapPin,
  MessageSquareWarning,
  ScanEye,
  Search,
  Settings,
  ShieldCheck,
  Users,
  Wrench,
} from "lucide-react";

const COMMAND_ITEMS = [
  { label: "Overview Dashboard", path: "/app", icon: LayoutDashboard, group: "Navigation" },
  { label: "Road Asset Registry", path: "/app/roads", icon: MapPin, group: "Modules" },
  { label: "Damage Detection Studio", path: "/app/detection", icon: ScanEye, group: "AI Engine" },
  { label: "Severity & Priority Center", path: "/app/severity", icon: AlertTriangle, group: "AI Engine" },
  { label: "Geographic Road Intelligence", path: "/app/map", icon: MapPin, group: "Spatial" },
  { label: "Field Inspection Studio", path: "/app/inspections", icon: ClipboardCheck, group: "Operations" },
  { label: "Maintenance & Repair Work Orders", path: "/app/maintenance", icon: Wrench, group: "Operations" },
  { label: "Predictive Maintenance Forecasts", path: "/app/predictive", icon: Activity, group: "AI Engine" },
  { label: "Complaint Management", path: "/app/complaints", icon: MessageSquareWarning, group: "Citizen" },
  { label: "Analytics & Reporting Studio", path: "/app/analytics", icon: BarChart3, group: "Insights" },
  { label: "AI Model Management Studio", path: "/app/models", icon: Brain, group: "AI Engine" },
  { label: "User Management", path: "/app/users", icon: Users, group: "Admin" },
  { label: "Audit & Health Logs", path: "/app/audit", icon: ShieldCheck, group: "Admin" },
  { label: "System Settings", path: "/app/settings", icon: Settings, group: "Admin" },
];

export const CommandPalette: React.FC<{ open: boolean; onClose: () => void }> = ({ open, onClose }) => {
  const [query, setQuery] = useState("");
  const navigate = useNavigate();

  useEffect(() => {
    if (!open) setQuery("");
  }, [open]);

  const filtered = COMMAND_ITEMS.filter(
    (item) =>
      item.label.toLowerCase().includes(query.toLowerCase()) ||
      item.group.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <AnimatePresence>
      {open && (
        <div className="fixed inset-0 z-[100] flex items-start justify-center pt-[12vh] px-4">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-[#102B20]/55 backdrop-blur-xs"
            onClick={onClose}
          />
          <motion.div
            initial={{ opacity: 0, scale: 0.96, y: -10 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96, y: -10 }}
            transition={{ duration: 0.16 }}
            className="relative w-full max-w-xl rounded-2xl bg-[#FAF8F2] border border-[#D8D1C1] shadow-2xl overflow-hidden"
          >
            <div className="flex items-center gap-3 px-4 py-3.5 border-b border-[#E3DDD0]">
              <Search className="w-4 h-4 text-[#C8794B]" />
              <input
                autoFocus
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Jump to module, road registry, detection studio..."
                className="w-full bg-transparent text-sm text-[#102B20] placeholder-[#7B827B] focus:outline-none"
              />
              <kbd className="text-[10px] px-2 py-0.5 rounded bg-[#EAE5D8] text-[#5C635C]">ESC</kbd>
            </div>
            <div className="max-h-80 overflow-y-auto p-2">
              {filtered.map((item) => {
                const Icon = item.icon;
                return (
                  <button
                    key={item.path}
                    onClick={() => {
                      navigate(item.path);
                      onClose();
                    }}
                    className="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-left hover:bg-[#102B20] hover:text-[#F5F2E9] text-[#272B27] transition-colors group"
                  >
                    <span className="flex items-center gap-3 text-sm font-medium">
                      <Icon className="w-4 h-4 text-[#C8794B]" />
                      {item.label}
                    </span>
                    <span className="text-[10px] uppercase tracking-wider text-[#7B827B] group-hover:text-[#A8B7A3]">
                      {item.group}
                    </span>
                  </button>
                );
              })}
              {filtered.length === 0 && (
                <div className="py-8 text-center text-sm text-[#5C635C]">No matching modules found.</div>
              )}
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
};
