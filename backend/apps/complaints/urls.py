from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.complaints.views import (
    ComplaintViewSet,
    PublicComplaintCreateView,
    PublicComplaintTrackView,
)

router = DefaultRouter()
router.register("complaints", ComplaintViewSet, basename="complaint")

urlpatterns = [
    path("public/complaints/", PublicComplaintCreateView.as_view(), name="public-complaint-create"),
    path("public/complaints/track/<str:tracking_number>/", PublicComplaintTrackView.as_view(), name="public-complaint-track"),
    path("", include(router.urls)),
]
