"""Role-based DRF permission classes for RoadEye."""

from __future__ import annotations

from rest_framework.permissions import SAFE_METHODS, BasePermission

STAFF_ROLES = {
    "super_admin",
    "commissioner",
    "engineer",
    "inspector",
    "supervisor",
    "contractor",
    "analytics",
}

ADMIN_ROLES = {"super_admin", "commissioner"}
ENGINEERING_ROLES = {"super_admin", "commissioner", "engineer", "supervisor"}
FIELD_ROLES = {"super_admin", "commissioner", "engineer", "inspector", "supervisor"}
MAINTENANCE_ROLES = {"super_admin", "commissioner", "engineer", "supervisor", "contractor"}


def user_has_role(user, allowed: set[str]) -> bool:
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    role_code = getattr(getattr(user, "role", None), "code", None)
    return role_code in allowed


class IsStaffMember(BasePermission):
    def has_permission(self, request, view) -> bool:
        return user_has_role(request.user, STAFF_ROLES)


class IsAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view) -> bool:
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return user_has_role(request.user, ADMIN_ROLES)


class IsEngineeringOrReadOnly(BasePermission):
    def has_permission(self, request, view) -> bool:
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return user_has_role(request.user, ENGINEERING_ROLES)


class IsFieldOrAbove(BasePermission):
    def has_permission(self, request, view) -> bool:
        return user_has_role(request.user, FIELD_ROLES)


class IsMaintenanceParticipant(BasePermission):
    def has_permission(self, request, view) -> bool:
        return user_has_role(request.user, MAINTENANCE_ROLES)
