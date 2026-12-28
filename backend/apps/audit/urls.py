from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.audit.views import (
    AuditLogViewSet,
    ErrorLogViewSet,
    HealthCheckView,
    SystemSettingViewSet,
)

router = DefaultRouter()
router.register("audit/logs", AuditLogViewSet, basename="audit-log")
router.register("audit/errors", ErrorLogViewSet, basename="error-log")
router.register("settings", SystemSettingViewSet, basename="system-setting")

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="health-check"),
    path("", include(router.urls)),
]
