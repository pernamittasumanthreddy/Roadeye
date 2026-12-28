import React from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bell, CheckCheck, ShieldCheck } from "lucide-react";
import { Badge, LoadingSkeleton, SectionHeader } from "@/components/ui/Primitives";
import { api, extractList } from "@/services/api";
import type { NotificationItem, UserProfile } from "@/types";
import { humanize } from "@/utilities/cn";

export const NotificationsPage: React.FC = () => {
  const qc = useQueryClient();
  const { data: items, isLoading } = useQuery({
    queryKey: ["notifications"],
    queryFn: async () => extractList<NotificationItem>((await api.get("/notifications/")).data),
  });

  const markAll = useMutation({
    mutationFn: () => api.post("/notifications/mark_all_read/"),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["notifications"] });
      void qc.invalidateQueries({ queryKey: ["unread-notifications"] });
    },
  });

  const markOne = useMutation({
    mutationFn: (id: string) => api.post(`/notifications/${id}/mark_read/`),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: ["notifications"] });
      void qc.invalidateQueries({ queryKey: ["unread-notifications"] });
    },
  });

  return (
    <div className="space-y-5">
      <SectionHeader
        eyebrow="Module 13"
        title="Notifications Center"
        subtitle="Critical damage alerts, inspection assignments, work-order updates, and complaint activity."
        actions={
          <button onClick={() => markAll.mutate()} className="px-4 py-2 rounded-full bg-[#102B20] text-[#F5F2E9] text-xs font-semibold inline-flex items-center gap-1.5">
            <CheckCheck className="w-4 h-4" /> Mark All Read
          </button>
        }
      />
      {isLoading ? (
        <LoadingSkeleton rows={4} />
      ) : (
        <div className="space-y-2.5">
          {items?.map((n) => (
            <div key={n.id} className={`re-card p-4 flex items-start justify-between gap-4 ${n.is_read ? "opacity-75" : "border-[#C8794B]/60"}`}>
              <div className="flex gap-3">
                <Bell className={`w-4 h-4 mt-1 shrink-0 ${n.severity === "critical" ? "text-[#A64B2A]" : "text-[#C8794B]"}`} />
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-semibold">{n.title}</span>
                    {!n.is_read && <Badge variant="copper">New</Badge>}
                  </div>
                  <p className="text-xs text-[#5C635C] dark:text-[#A8B7A3] mt-0.5">{n.message}</p>
                </div>
              </div>
              {!n.is_read && (
                <button onClick={() => markOne.mutate(n.id)} className="text-xs font-semibold text-[#C8794B] whitespace-nowrap">
                  Mark read
                </button>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export const UsersPage: React.FC = () => {
  const qc = useQueryClient();
  const { data: users, isLoading } = useQuery({
    queryKey: ["users"],
    queryFn: async () => extractList<UserProfile>((await api.get("/users/")).data),
  });
  const toggleActive = useMutation({
    mutationFn: (id: string) => api.post(`/users/${id}/toggle_active/`),
    onSuccess: () => void qc.invalidateQueries({ queryKey: ["users"] }),
  });

  if (isLoading) return <LoadingSkeleton rows={5} />;

  return (
    <div className="space-y-5">
      <SectionHeader
        eyebrow="Module 01 • RBAC"
        title="User Management"
        subtitle="Manage municipal staff, contractors, reporting officers, roles, and account activation status."
      />
      <div className="re-card overflow-x-auto">
        <table className="w-full text-xs">
          <thead className="bg-[#FAF8F2] dark:bg-[#102B20] border-b border-[var(--re-border)] text-left text-[#6F766F]">
            <tr>
              <th className="p-3.5">User</th>
              <th className="p-3.5">Role</th>
              <th className="p-3.5">Department</th>
              <th className="p-3.5">Status</th>
              <th className="p-3.5 text-right">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-[var(--re-border)]">
            {users?.map((u) => (
              <tr key={u.id}>
                <td className="p-3.5">
                  <div className="font-semibold">{u.full_name}</div>
                  <div className="text-[11px] text-[#6F766F]">{u.email}</div>
                </td>
                <td className="p-3.5"><Badge variant="forest">{u.role_name}</Badge></td>
                <td className="p-3.5">{u.department_name || "—"}</td>
                <td className="p-3.5"><Badge variant={u.is_active ? "low" : "critical"}>{u.is_active ? "Active" : "Disabled"}</Badge></td>
                <td className="p-3.5 text-right">
                  <button onClick={() => toggleActive.mutate(u.id)} className="text-xs font-semibold text-[#C8794B] hover:underline">
                    {u.is_active ? "Deactivate" : "Activate"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export const AuditPage: React.FC = () => {
  const { data: health } = useQuery({ queryKey: ["health"], queryFn: async () => (await api.get("/health/")).data });
  const { data: logs, isLoading } = useQuery({ queryKey: ["audit-logs"], queryFn: async () => extractList<any>((await api.get("/audit/logs/")).data) });

  return (
    <div className="space-y-5">
      <SectionHeader
        eyebrow="Module 14"
        title="Audit & System Health"
        subtitle="System activity trails, mutating API logs, and live platform health telemetry."
      />
      <div className="re-card-dark p-5 grid sm:grid-cols-4 gap-4 text-xs">
        <div><div className="text-[#A8B7A3]">Status</div><div className="font-editorial text-2xl text-[#C8794B]">{humanize(health?.status)}</div></div>
        <div><div className="text-[#A8B7A3]">Database</div><div className="font-semibold mt-1">{humanize(health?.database)}</div></div>
        <div><div className="text-[#A8B7A3]">AI Engine</div><div className="font-mono text-[11px] mt-1">{health?.ai_engine}</div></div>
        <div><div className="text-[#A8B7A3]">Demo Mode</div><div className="font-semibold mt-1">{health?.demo_mode ? "Enabled" : "Production"}</div></div>
      </div>
      {isLoading ? (
        <LoadingSkeleton rows={5} />
      ) : (
        <div className="re-card overflow-x-auto">
          <table className="w-full text-xs">
            <thead className="bg-[#FAF8F2] dark:bg-[#102B20] border-b border-[var(--re-border)] text-left text-[#6F766F]">
              <tr><th className="p-3">User</th><th className="p-3">Action</th><th className="p-3">Module</th><th className="p-3">HTTP</th><th className="p-3">Time</th></tr>
            </thead>
            <tbody className="divide-y divide-[var(--re-border)]">
              {logs?.map((l: any) => (
                <tr key={l.id}>
                  <td className="p-3">{l.user_email}</td>
                  <td className="p-3 font-mono text-[11px]">{l.action}</td>
                  <td className="p-3">{humanize(l.resource_type)}</td>
                  <td className="p-3"><Badge variant={l.status_code < 400 ? "low" : "critical"}>{l.status_code}</Badge></td>
                  <td className="p-3 text-[#6F766F]">{new Date(l.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export const SettingsPage: React.FC = () => {
  const { data: settings, isLoading } = useQuery({
    queryKey: ["system-settings"],
    queryFn: async () => extractList<any>((await api.get("/settings/")).data),
  });

  if (isLoading) return <LoadingSkeleton rows={4} />;

  return (
    <div className="space-y-5">
      <SectionHeader
        eyebrow="Module 14"
        title="System Configuration"
        subtitle="Inspect platform transparency flags, AI engine defaults, and security parameters."
      />
      <div className="grid md:grid-cols-2 gap-4">
        {settings?.map((s: any) => (
          <div key={s.id} className="re-card p-5 space-y-2">
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-[#C8794B]" />
              <h3 className="font-mono text-sm font-bold">{s.key}</h3>
              <Badge variant="sage">{s.category}</Badge>
            </div>
            <p className="text-xs text-[#5C635C]">{s.description}</p>
            <pre className="p-3 rounded-lg bg-[#FAF8F2] dark:bg-[#102B20] border border-[var(--re-border)] text-[11px] overflow-x-auto">
              {JSON.stringify(s.value_json, null, 2)}
            </pre>
          </div>
        ))}
      </div>
    </div>
  );
};
