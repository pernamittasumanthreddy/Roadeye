from rest_framework import permissions, serializers, viewsets

from apps.severity.models import SeverityAssessment


class SeverityAssessmentSerializer(serializers.ModelSerializer):
    defect_code = serializers.CharField(source="detection.defect_code", read_only=True)
    category_name = serializers.CharField(source="detection.category.name", read_only=True)
    road_code = serializers.CharField(source="detection.road.road_code", read_only=True, default="")
    road_name = serializers.CharField(source="detection.road.name", read_only=True, default="")
    estimated_area_sqm = serializers.FloatField(source="detection.estimated_area_sqm", read_only=True)
    measurement_source = serializers.CharField(source="detection.measurement_source", read_only=True)

    class Meta:
        model = SeverityAssessment
        fields = [
            "id",
            "detection",
            "defect_code",
            "category_name",
            "road_code",
            "road_name",
            "score",
            "level",
            "area_component",
            "type_component",
            "confidence_component",
            "road_importance_component",
            "history_component",
            "is_field_verified",
            "estimated_area_sqm",
            "verified_area_sqm",
            "verified_depth_cm",
            "measurement_source",
            "explanation",
            "created_at",
        ]


class SeverityAssessmentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SeverityAssessmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["level", "is_field_verified"]

    def get_queryset(self):
        return SeverityAssessment.objects.select_related("detection", "detection__category", "detection__road").all()
