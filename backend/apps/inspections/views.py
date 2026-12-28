from __future__ import annotations

import uuid

from django.utils import timezone
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from utilities.permissions import IsFieldOrAbove

from apps.inspections.models import Inspection
from apps.notifications.models import Notification


class InspectionSerializer(serializers.ModelSerializer):
    road_code = serializers.CharField(source="road.road_code", read_only=True)
    road_name = serializers.CharField(source="road.name", read_only=True)
    ward_name = serializers.CharField(source="road.ward.name", read_only=True)
    inspector_name = serializers.CharField(source="inspector.full_name", read_only=True, default="Unassigned")
    image_count = serializers.IntegerField(source="images.count", read_only=True)

    class Meta:
        model = Inspection
        fields = [
            "id",
            "reference_code",
            "road",
            "road_code",
            "road_name",
            "ward_name",
            "inspector",
            "inspector_name",
            "scheduled_date",
            "completed_at",
            "status",
            "latitude",
            "longitude",
            "weather_condition",
            "surface_observations",
            "inspector_notes",
            "summary",
            "checklist_json",
            "image_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["reference_code", "completed_at"]


class InspectionViewSet(viewsets.ModelViewSet):
    serializer_class = InspectionSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status", "road", "inspector"]
    search_fields = ["reference_code", "road__name", "road__road_code", "surface_observations"]

    def get_queryset(self):
        return Inspection.objects.select_related("road", "road__ward", "inspector").all()

    def perform_create(self, serializer):
        ref = f"INS-{timezone.now().year}-{str(uuid.uuid4())[:6].upper()}"
        inspection = serializer.save(reference_code=ref, created_by=self.request.user)
        if inspection.inspector:
            Notification.objects.create(
                recipient=inspection.inspector,
                notification_type="inspection_assigned",
                title=f"Inspection {ref} assigned",
                message=f"Field inspection scheduled on {inspection.road.name} for {inspection.scheduled_date}.",
                link_url="/app/inspections",
                severity="info",
            )

    @action(detail=True, methods=["post"], permission_classes=[IsFieldOrAbove])
    def advance_status(self, request, pk=None):
        inspection = self.get_object()
        next_status = request.data.get("status")
        valid = {"scheduled", "in_progress", "submitted", "verified", "closed"}
        if next_status not in valid:
            return Response({"detail": "Invalid status."}, status=status.HTTP_400_BAD_REQUEST)
        inspection.status = next_status
        if next_status in {"submitted", "verified", "closed"} and not inspection.completed_at:
            inspection.completed_at = timezone.now()
        if request.data.get("summary"):
            inspection.summary = request.data["summary"]
        inspection.save()
        return Response(InspectionSerializer(inspection).data)

    @action(detail=False, methods=["get"])
    def checklist_template(self, request):
        """Standardized IRC:82-aligned pavement inspection checklist template."""
        return Response(
            {
                "standard": "IRC:82 Pavement Maintenance Guidelines",
                "items": [
                    {"key": "surface_potholes", "label": "Pothole presence & depth taped (cm)", "required": True},
                    {"key": "cracking_pattern", "label": "Crack orientation & fatigue mesh noted", "required": True},
                    {"key": "shoulder_condition", "label": "Edge drop-off & kerb drainage checked", "required": True},
                    {"key": "waterlogging_risk", "label": "Standing water / camber slope verified", "required": True},
                    {"key": "markings_visibility", "label": "Zebra crossings & lane paint visibility", "required": False},
                    {"key": "safety_signage", "label": "Hazard signage / cones placed if critical", "required": True},
                ],
            }
        )
