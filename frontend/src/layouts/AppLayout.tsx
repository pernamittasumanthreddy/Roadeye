import React, { useEffect, useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { motion, AnimatePresence } from "framer-motion";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bell,
  Brain,
  ClipboardCheck,
  LayoutDashboard,
  LogOut,
  Map,
  Menu,
  MessageSquareWarning,
  Moon,
  Route as RouteIcon,
  ScanEye,
  Search,
  Settings,
  ShieldCheck,
  Sun,
  Users,
  Wrench,
  X,
} from "lucide-react";
import { BrandLogo } from "@/components/BrandLogo";
import { CommandPalette } from "@/components/CommandPalette";
import { useAuth } from "@/contexts/AuthContext";
import { useTheme } from "@/contexts/ThemeContext";
import { api } from "@/services/api";
import { cn } from "@/utilities/cn";

const NAV_ITEMS = [
  { to: "/app", label: "Overview", icon: LayoutDashboard, end: true },
  { to: "/app/roads", label: "Road Registry", icon: RouteIcon },
  { to: "/app/detection", label: "Damage Detection", icon: ScanEye },
  { to: "/app/severity", label: "Severity Engine", icon: AlertTriangle },
  { to: "/app/inspections", label: "Inspection Studio", icon: ClipboardCheck },
  { to: "/app/map", label: "Geographic Intelligence", icon: Map },
  { to: "/app/maintenance", label: "Repair Management", icon: Wrench },
  { to: "/app/predictive", label: "Predictive Maintenance", icon: Activity },
  { to: "/app/complaints", label: "Complaint Management", icon: MessageSquareWarning },
  { to: "/app/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/app/models", label: "AI Model Studio", icon: Brain },
  { to: "/app/users", label: "User Management", icon: Users },
  { to: "/app/audit", label: "Audit & Health", icon: ShieldCheck },
  { to: "/app/settings", label: "Settings", icon: Settings },
];

export const AppLayout: React.FC = () => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [globalSearch, setGlobalSearch] = useState("");

  const { data: unreadData } = useQuery({
    queryKey: ["unread-notifications"],
    queryFn: async () => (await api.get<{ unread: number }>("/notifications/unread_count/")).data,
    refetchInterval: 30000,
  });

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPaletteOpen((p) => !p);
      } else if (e.key === "Escape") {
        setPaletteOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (globalSearch.trim()) {
      navigate(`/app/roads?q=${encodeURIComponent(globalSearch.trim())}`);
    }
  };

  const SidebarContent = (
    <div className="flex flex-col h-full bg-[#102B20] text-[#F5F2E9] select-none">
      <div className="px-5 py-5 border-b border-[#1F4A38] flex items-center justify-between">
        <button onClick={() => navigate("/")} className="text-left focus:outline-none">
          <BrandLogo light />
        </button>
        <button onClick={() => setSidebarOpen(false)} className="lg:hidden p-1.5 rounded-lg hover:bg-[#17392B]">
          <X className="w-5 h-5" />
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto py-4 px-3 space-y-0.5">
        <div className="px-3 pb-2 text-[10px] uppercase tracking-[0.22em] text-[#A8B7A3]/80">
          Workspace Modules
        </div>
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) =>
                cn(
                  "flex items-center gap-3 px-3 py-2.5 rounded-xl text-[13px] font-medium transition-all",
                  isActive
                    ? "bg-[#17392B] text-[#F5F2E9] border border-[#C8794B]/45 shadow-sm"
                    : "text-[#C7D1C4] hover:bg-[#17392B]/65 hover:text-[#F5F2E9] border border-transparent"
                )
              }
            >
              {({ isActive }) => (
                <>
                  <Icon className={cn("w-4 h-4 shrink-0", isActive ? "text-[#C8794B]" : "text-[#A8B7A3]")} strokeWidth={1.75} />
                  <span className="truncate">{item.label}</span>
                </>
              )}
            </NavLink>
          );
        })}
      </nav>

      <div className="p-4 border-t border-[#1F4A38] space-y-3">
        <div className="rounded-xl bg-[#17392B] border border-[#2A5542] p-3">
          <div className="flex items-center gap-2 text-[11px] font-semibold text-[#C8794B]">
            <span className="w-2 h-2 rounded-full bg-[#C8794B] animate-pulse" />
            Local CV Baseline Mode
          </div>
          <p className="text-[11px] text-[#A8B7A3] mt-1 leading-snug">
            Running local OpenCV analysis with transparent demo data tagging.
          </p>
        </div>
        <button
          onClick={handleLogout}
          className="w-full flex items-center justify-center gap-2 px-3 py-2 rounded-xl text-xs font-medium text-[#D7DFD3] hover:bg-[#17392B] hover:text-white transition-colors"
        >
          <LogOut className="w-3.5 h-3.5" />
          Sign Out
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-[var(--re-bg)] text-[var(--re-ink)]">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:block w-64 shrink-0 sticky top-0 h-screen">{SidebarContent}</aside>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {sidebarOpen && (
          <div className="fixed inset-0 z-50 lg:hidden flex">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-[#102B20]/60"
              onClick={() => setSidebarOpen(false)}
            />
            <motion.aside
              initial={{ x: -280 }}
              animate={{ x: 0 }}
              exit={{ x: -280 }}
              transition={{ type: "spring", stiffness: 320, damping: 32 }}
              className="relative w-64 max-w-[82vw] h-full shadow-2xl"
            >
              {SidebarContent}
            </motion.aside>
          </div>
        )}
      </AnimatePresence>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Horizontal Bar */}
        <header className="sticky top-0 z-30 h-16 px-4 md:px-7 bg-[#FAF8F2]/92 dark:bg-[#12261D]/92 backdrop-blur border-b border-[var(--re-border)] flex items-center justify-between gap-4">
          <div className="flex items-center gap-3 flex-1 max-w-xl">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-lg border border-[var(--re-border)] hover:bg-[#EAE5D8]"
              aria-label="Open menu"
            >
              <Menu className="w-4 h-4" />
            </button>
            <form onSubmit={handleSearchSubmit} className="relative flex-1 hidden sm:block">
              <Search className="w-4 h-4 text-[#7B827B] absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                value={globalSearch}
                onChange={(e) => setGlobalSearch(e.target.value)}
                placeholder="Search roads, wards, codes..."
                className="w-full h-9 pl-10 pr-4 rounded-full bg-white dark:bg-[#183327] border border-[var(--re-border)] text-xs focus:outline-none focus:border-[#C8794B]"
              />
            </form>
            <button
              onClick={() => setPaletteOpen(true)}
              className="hidden md:inline-flex items-center gap-2 h-9 px-3.5 rounded-full border border-[var(--re-border)] bg-white dark:bg-[#183327] text-xs text-[#5C635C] dark:text-[#A8B7A3] hover:border-[#C8794B] transition-colors"
            >
              <span>Quick jump</span>
              <kbd className="text-[10px] px-1.5 py-0.5 rounded bg-[#EAE5D8] dark:bg-[#102B20] text-[#102B20] dark:text-[#A8B7A3]">
                Ctrl K
              </kbd>
            </button>
          </div>

          <div className="flex items-center gap-2 md:gap-3">
            <button
              onClick={() => navigate("/app/notifications")}
              className="relative p-2 rounded-full border border-[var(--re-border)] bg-white dark:bg-[#183327] hover:border-[#C8794B] transition-colors"
              title="Notifications"
            >
              <Bell className="w-4 h-4" />
              {(unreadData?.unread ?? 0) > 0 && (
                <span className="absolute -top-0.5 -right-0.5 min-w-[17px] h-[17px] px-1 rounded-full bg-[#C8794B] text-white text-[10px] font-bold flex items-center justify-center">
                  {unreadData?.unread}
                </span>
              )}
            </button>

            <button
              onClick={toggleTheme}
              className="p-2 rounded-full border border-[var(--re-border)] bg-white dark:bg-[#183327] hover:border-[#C8794B] transition-colors"
              title="Toggle theme"
            >
              {theme === "dark" ? <Sun className="w-4 h-4 text-[#C8794B]" /> : <Moon className="w-4 h-4 text-[#102B20]" />}
            </button>

            <div className="hidden sm:flex items-center gap-2.5 pl-2 border-l border-[var(--re-border)]">
              <div className="w-8 h-8 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold flex items-center justify-center border border-[#C8794B]/40">
                {user?.avatar_initials || "RE"}
              </div>
              <div className="leading-tight text-left">
                <div className="text-xs font-semibold">{user?.full_name || "Operator"}</div>
                <div className="text-[10px] text-[#C8794B] font-medium">{user?.role_name || "Member"}</div>
              </div>
            </div>
          </div>
        </header>

        <main id="main-content" className="flex-1 p-4 md:p-7 max-w-[1600px] w-full mx-auto">
          <Outlet />
        </main>
      </div>

      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} />
    </div>
  );
};
