from rest_framework import permissions, serializers, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from utilities.permissions import IsAdminOrReadOnly

from ai_engine.prediction.predictive_models import compare_deterioration_models
from apps.model_registry.models import AIModel, ModelEvaluation, ModelVersion, TrainingDataset


class TrainingDatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingDataset
        fields = "__all__"


class ModelEvaluationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ModelEvaluation
        fields = "__all__"


class ModelVersionSerializer(serializers.ModelSerializer):
    model_name = serializers.CharField(source="ai_model.name", read_only=True)
    task_type = serializers.CharField(source="ai_model.task_type", read_only=True)
    evaluations = ModelEvaluationSerializer(many=True, read_only=True)

    class Meta:
        model = ModelVersion
        fields = [
            "id",
            "ai_model",
            "model_name",
            "task_type",
            "version_tag",
            "dataset",
            "status",
            "weights_path",
            "hyperparameters",
            "notes",
            "evaluations",
            "created_at",
        ]


class AIModelSerializer(serializers.ModelSerializer):
    versions = ModelVersionSerializer(many=True, read_only=True)

    class Meta:
        model = AIModel
        fields = ["id", "name", "task_type", "framework", "description", "versions", "created_at"]


class TrainingDatasetViewSet(viewsets.ModelViewSet):
    queryset = TrainingDataset.objects.all()
    serializer_class = TrainingDatasetSerializer
    permission_classes = [IsAdminOrReadOnly]


class AIModelViewSet(viewsets.ModelViewSet):
    queryset = AIModel.objects.prefetch_related("versions__evaluations").all()
    serializer_class = AIModelSerializer
    permission_classes = [IsAdminOrReadOnly]


class ModelVersionViewSet(viewsets.ModelViewSet):
    queryset = ModelVersion.objects.select_related("ai_model", "dataset").prefetch_related("evaluations").all()
    serializer_class = ModelVersionSerializer
    permission_classes = [IsAdminOrReadOnly]

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrReadOnly])
    def activate(self, request, pk=None):
        version = self.get_object()
        ModelVersion.objects.filter(ai_model=version.ai_model, status="active").update(status="archived")
        version.status = "active"
        version.save(update_fields=["status"])
        return Response(ModelVersionSerializer(version).data)

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrReadOnly])
    def run_baseline_benchmark(self, request, pk=None):
        """Run a real local CPU Random Forest vs XGBoost benchmark and record metrics."""
        version = self.get_object()
        report = compare_deterioration_models()
        rec = report["recommended_model"]
        best = report["models"][rec]
        ev = ModelEvaluation.objects.create(
            model_version=version,
            dataset_label=f"{report['data_source']} (n={report['sample_count']})",
            is_baseline_benchmark=report["data_source"] == "synthetic_baseline",
            mae=best["mae"],
            rmse=best["rmse"],
            r2_score=best["r2"],
            notes=f"Automated local CPU comparison; recommended={rec}.",
        )
        return Response({"evaluation": ModelEvaluationSerializer(ev).data, "comparison": report})


class ModelEvaluationViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ModelEvaluation.objects.select_related("model_version", "model_version__ai_model").all()
    serializer_class = ModelEvaluationSerializer
    permission_classes = [permissions.IsAuthenticated]
