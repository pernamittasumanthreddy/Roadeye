from django.conf import settings
from django.db import connection
from rest_framework import permissions, serializers, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from utilities.permissions import ADMIN_ROLES, IsAdminOrReadOnly, user_has_role

from apps.audit.models import AuditLog, ErrorLog, SystemSetting


class IsAdminOnly(permissions.BasePermission):
    def has_permission(self, request, view) -> bool:
        return user_has_role(request.user, ADMIN_ROLES)


class AuditLogSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source="user.email", read_only=True, default="anonymous")

    class Meta:
        model = AuditLog
        fields = ["id", "user_email", "action", "resource_type", "status_code", "ip_address", "user_agent", "metadata", "created_at"]


class ErrorLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ErrorLog
        fields = ["id", "path", "method", "error_type", "message", "created_at"]


class SystemSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSetting
        fields = ["id", "key", "value_json", "category", "description", "updated_at"]


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("user").all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminOnly]
    filterset_fields = ["resource_type", "status_code"]
    search_fields = ["action", "user__email"]


class ErrorLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ErrorLog.objects.all()
    serializer_class = ErrorLogSerializer
    permission_classes = [IsAdminOnly]


class SystemSettingViewSet(viewsets.ModelViewSet):
    queryset = SystemSetting.objects.all()
    serializer_class = SystemSettingSerializer
    permission_classes = [IsAdminOrReadOnly]

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)


class HealthCheckView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        db_ok = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            db_ok = False
        return Response(
            {
                "status": "healthy" if db_ok else "degraded",
                "database": "connected" if db_ok else "unreachable",
                "demo_mode": bool(getattr(settings, "ROADEYE_DEMO_MODE", False)),
                "ai_engine": "opencv_cv_baseline" if not getattr(settings, "ROADEYE_YOLO_WEIGHTS_PATH", "") else "custom_yolo_configured",
                "version": "1.0.0",
            }
        )
