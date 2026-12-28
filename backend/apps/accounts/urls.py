from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.views import (
    DepartmentViewSet,
    LoginActivityViewSet,
    LoginView,
    LogoutView,
    MeView,
    MunicipalityViewSet,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    RegisterView,
    RoleViewSet,
    UserViewSet,
    WardViewSet,
)

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("roles", RoleViewSet, basename="role")
router.register("municipalities", MunicipalityViewSet, basename="municipality")
router.register("departments", DepartmentViewSet, basename="department")
router.register("wards", WardViewSet, basename="ward")
router.register("login-activities", LoginActivityViewSet, basename="login-activity")

urlpatterns = [
    path("auth/login/", LoginView.as_view(), name="auth-login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("auth/register/", RegisterView.as_view(), name="auth-register"),
    path("auth/me/", MeView.as_view(), name="auth-me"),
    path("auth/password-reset/", PasswordResetRequestView.as_view(), name="password-reset"),
    path("auth/password-reset/confirm/", PasswordResetConfirmView.as_view(), name="password-reset-confirm"),
    path("", include(router.urls)),
]
