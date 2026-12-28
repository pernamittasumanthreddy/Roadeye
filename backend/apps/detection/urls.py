from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.detection.views import (
    AnalyzeMediaView,
    DamageCategoryViewSet,
    DamageDetectionViewSet,
    DetectionJobViewSet,
    EngineInfoView,
)

router = DefaultRouter()
router.register("categories", DamageCategoryViewSet, basename="damage-category")
router.register("jobs", DetectionJobViewSet, basename="detection-job")
router.register("detections", DamageDetectionViewSet, basename="damage-detection")

urlpatterns = [
    path("analyze/", AnalyzeMediaView.as_view(), name="detection-analyze"),
    path("engine-info/", EngineInfoView.as_view(), name="detection-engine-info"),
    path("", include(router.urls)),
]
