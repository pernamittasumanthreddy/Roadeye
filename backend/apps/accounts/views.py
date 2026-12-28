"""Authentication, profile, RBAC role, ward, and login history views."""

from __future__ import annotations

from django.contrib.auth import authenticate
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from utilities.base import get_client_ip
from utilities.permissions import ADMIN_ROLES, IsAdminOrReadOnly, user_has_role

from apps.accounts.models import (
    Department,
    LoginActivity,
    Municipality,
    PasswordResetToken,
    Role,
    User,
    Ward,
)
from apps.accounts.serializers import (
    DepartmentSerializer,
    LoginActivitySerializer,
    MunicipalitySerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    RoleSerializer,
    UserSummarySerializer,
    WardSerializer,
)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = str(request.data.get("email", "")).strip().lower()
        password = str(request.data.get("password", ""))
        ip = get_client_ip(request)
        ua = request.META.get("HTTP_USER_AGENT", "")[:250]

        user = authenticate(request, email=email, password=password)
        if user is None:
            LoginActivity.objects.create(
                email_attempted=email,
                success=False,
                ip_address=ip or None,
                user_agent=ua,
                reason="Invalid credentials or inactive account",
            )
            return Response(
                {"detail": "Invalid email or password."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        user.last_login = timezone.now()
        user.last_login_ip = ip or None
        user.save(update_fields=["last_login", "last_login_ip"])

        LoginActivity.objects.create(
            user=user,
            email_attempted=email,
            success=True,
            ip_address=ip or None,
            user_agent=ua,
            reason="Authenticated via JWT",
        )
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSummarySerializer(user).data,
            }
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        return Response({"detail": "Signed out cleanly."})


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSummarySerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)

    def patch(self, request):
        allowed = {k: v for k, v in request.data.items() if k in {"full_name", "phone"}}
        serializer = UserSummarySerializer(request.user, data=allowed, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower()
        user = User.objects.filter(email=email, is_active=True).first()
        payload = {"detail": "If an active account matches that email, a password reset instruction has been issued."}
        if user:
            reset = PasswordResetToken.issue(user)
            # In local dev mode return reference token notice; in prod this is emailed.
            from django.conf import settings

            if settings.DEBUG or getattr(settings, "ROADEYE_DEMO_MODE", False):
                payload["dev_reset_token"] = reset.token
        return Response(payload)


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reset = PasswordResetToken.objects.filter(token=serializer.validated_data["token"]).select_related("user").first()
        if not reset or not reset.is_valid:
            return Response({"detail": "Invalid or expired reset token."}, status=status.HTTP_400_BAD_REQUEST)
        reset.user.set_password(serializer.validated_data["new_password"])
        reset.user.save(update_fields=["password"])
        reset.used_at = timezone.now()
        reset.save(update_fields=["used_at"])
        return Response({"detail": "Password updated successfully."})


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related("role", "department", "municipality").all()
    serializer_class = UserSummarySerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["is_active", "role__code", "department"]
    search_fields = ["email", "full_name", "employee_id"]

    @action(detail=True, methods=["post"])
    def toggle_active(self, request, pk=None):
        if not user_has_role(request.user, ADMIN_ROLES):
            return Response({"detail": "Administrator privileges required."}, status=status.HTTP_403_FORBIDDEN)
        target = self.get_object()
        if target.id == request.user.id:
            return Response({"detail": "Cannot deactivate your own account."}, status=status.HTTP_400_BAD_REQUEST)
        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
        return Response(UserSummarySerializer(target).data)


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [permissions.IsAuthenticated]


class MunicipalityViewSet(viewsets.ModelViewSet):
    queryset = Municipality.objects.all()
    serializer_class = MunicipalitySerializer
    permission_classes = [IsAdminOrReadOnly]


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.select_related("municipality").all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAdminOrReadOnly]


class WardViewSet(viewsets.ModelViewSet):
    queryset = Ward.objects.select_related("municipality").all()
    serializer_class = WardSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ["municipality", "zone"]
    search_fields = ["name", "zone"]

    def get_permissions(self):
        if self.request.method in permissions.SAFE_METHODS:
            return [permissions.AllowAny()]
        return [IsAdminOrReadOnly()]


class LoginActivityViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LoginActivity.objects.select_related("user").all()
    serializer_class = LoginActivitySerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["success"]

    def get_queryset(self):
        qs = super().get_queryset()
        if user_has_role(self.request.user, ADMIN_ROLES):
            return qs
        return qs.filter(user=self.request.user)
