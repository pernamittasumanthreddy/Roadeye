from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.roads.views import RoadConditionHistoryViewSet, RoadSegmentViewSet, RoadViewSet

router = DefaultRouter()
router.register("roads", RoadViewSet, basename="road")
router.register("road-segments", RoadSegmentViewSet, basename="road-segment")
router.register("road-condition-history", RoadConditionHistoryViewSet, basename="road-condition-history")

urlpatterns = [path("", include(router.urls))]
