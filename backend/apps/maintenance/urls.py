from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.maintenance.views import ContractorViewSet, WorkOrderViewSet

router = DefaultRouter()
router.register("contractors", ContractorViewSet, basename="contractor")
router.register("work-orders", WorkOrderViewSet, basename="work-order")

urlpatterns = [path("", include(router.urls))]
