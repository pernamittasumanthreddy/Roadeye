"""Centralized role-capability matrix for RoadEye RBAC."""

from __future__ import annotations

ROLE_CAPABILITIES: dict[str, frozenset[str]] = {
    "super_admin": frozenset({"*"}),
    "commissioner": frozenset({"view_all", "approve_repairs", "export_reports", "manage_users"}),
    "engineer": frozenset({"verify_detections", "manage_roads", "create_work_orders", "approve_repairs", "export_reports"}),
    "inspector": frozenset({"upload_evidence", "submit_inspections", "verify_field_measurements"}),
    "supervisor": frozenset({"assign_contractors", "track_sla", "manage_work_orders"}),
    "contractor": frozenset({"update_assigned_repairs", "upload_repair_proof"}),
    "analytics": frozenset({"view_analytics", "run_benchmarks", "export_reports"}),
    "citizen": frozenset({"submit_complaint", "track_own_complaint", "submit_feedback"}),
}


def role_can(role_code: str, capability: str) -> bool:
    caps = ROLE_CAPABILITIES.get(role_code, frozenset())
    return "*" in caps or capability in caps
