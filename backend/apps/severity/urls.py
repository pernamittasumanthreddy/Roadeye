from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.severity.views import SeverityAssessmentViewSet

router = DefaultRouter()
router.register("severity-assessments", SeverityAssessmentViewSet, basename="severity-assessment")

urlpatterns = [path("", include(router.urls))]
