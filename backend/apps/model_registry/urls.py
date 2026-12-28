from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.model_registry.views import (
    AIModelViewSet,
    ModelEvaluationViewSet,
    ModelVersionViewSet,
    TrainingDatasetViewSet,
)

router = DefaultRouter()
router.register("ai-models", AIModelViewSet, basename="ai-model")
router.register("model-versions", ModelVersionViewSet, basename="model-version")
router.register("datasets", TrainingDatasetViewSet, basename="training-dataset")
router.register("evaluations", ModelEvaluationViewSet, basename="model-evaluation")

urlpatterns = [path("", include(router.urls))]
