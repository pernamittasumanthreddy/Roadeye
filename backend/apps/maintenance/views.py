from __future__ import annotations

import uuid

from django.utils import timezone
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from utilities.permissions import IsMaintenanceParticipant

from apps.maintenance.models import Contractor, RepairActivity, RepairEvidence, WorkOrder, compute_repair_priority
from apps.notifications.models import Notification


class ContractorSerializer(serializers.ModelSerializer):
    active_orders = serializers.SerializerMethodField()

    class Meta:
        model = Contractor
        fields = [
            "id",
            "name",
            "registration_number",
            "contact_person",
            "phone",
            "email",
            "specialization",
            "rating",
            "active_crews",
            "is_active",
            "active_orders",
        ]

    def get_active_orders(self, obj) -> int:
        return obj.work_orders.exclude(status="closed").count()


class RepairActivitySerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source="actor.full_name", read_only=True, default="System")

    class Meta:
        model = RepairActivity
        fields = ["id", "status_from", "status_to", "note", "actor_name", "created_at"]


class RepairEvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = RepairEvidence
        fields = ["id", "work_order", "stage", "photo", "caption", "created_at"]


class WorkOrderSerializer(serializers.ModelSerializer):
    road_code = serializers.CharField(source="road.road_code", read_only=True)
    road_name = serializers.CharField(source="road.name", read_only=True)
    ward_name = serializers.CharField(source="road.ward.name", read_only=True)
    contractor_name = serializers.CharField(source="contractor.name", read_only=True, default="Unassigned")
    activities = RepairActivitySerializer(many=True, read_only=True)
    evidence = RepairEvidenceSerializer(many=True, read_only=True)

    class Meta:
        model = WorkOrder
        fields = [
            "id",
            "order_number",
            "title",
            "road",
            "road_code",
            "road_name",
            "ward_name",
            "detection",
            "contractor",
            "contractor_name",
            "assigned_team",
            "status",
            "priority_level",
            "priority_score",
            "priority_explanation",
            "estimated_cost_inr",
            "actual_cost_inr",
            "materials_required",
            "target_completion_date",
            "completed_at",
            "notes",
            "activities",
            "evidence",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["order_number", "priority_level", "priority_score", "priority_explanation", "completed_at"]


class ContractorViewSet(viewsets.ModelViewSet):
    queryset = Contractor.objects.all()
    serializer_class = ContractorSerializer
    permission_classes = [permissions.IsAuthenticated]


class WorkOrderViewSet(viewsets.ModelViewSet):
    serializer_class = WorkOrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status", "priority_level", "road", "contractor"]
    search_fields = ["order_number", "title", "road__name", "road__road_code"]

    def get_queryset(self):
        return WorkOrder.objects.select_related("road", "road__ward", "contractor", "detection").prefetch_related("activities__actor", "evidence")

    def perform_create(self, serializer):
        road = serializer.validated_data["road"]
        detection = serializer.validated_data.get("detection")
        sev_score = 55.0
        if detection and hasattr(detection, "severity_assessment"):
            sev_score = detection.severity_assessment.score
        complaints = road.complaints.exclude(status="closed").count()
        recurrence = road.damage_detections.count()
        prio = compute_repair_priority(
            severity_score=sev_score,
            daily_traffic=road.daily_traffic_estimate,
            near_critical_infra=road.near_critical_infra,
            open_complaints=complaints,
            recurrence_count=recurrence,
        )
        order_no = f"WO-{timezone.now().year}-{str(uuid.uuid4())[:6].upper()}"
        wo = serializer.save(order_number=order_no, created_by=self.request.user, **prio)
        RepairActivity.objects.create(
            work_order=wo,
            actor=self.request.user,
            status_from="",
            status_to=wo.status,
            note="Work order initialized with automated priority scoring.",
        )

    @action(detail=True, methods=["post"], permission_classes=[IsMaintenanceParticipant])
    def transition(self, request, pk=None):
        wo = self.get_object()
        next_status = request.data.get("status")
        valid_statuses = {c[0] for c in WorkOrder.STATUS_CHOICES}
        if next_status not in valid_statuses:
            return Response({"detail": "Invalid workflow status."}, status=status.HTTP_400_BAD_REQUEST)
        old = wo.status
        wo.status = next_status
        if next_status == "closed" and not wo.completed_at:
            wo.completed_at = timezone.now()
        if request.data.get("actual_cost_inr") not in (None, ""):
            wo.actual_cost_inr = request.data["actual_cost_inr"]
        wo.save()
        RepairActivity.objects.create(
            work_order=wo,
            actor=request.user,
            status_from=old,
            status_to=next_status,
            note=request.data.get("note", f"Transitioned from {old} to {next_status}."),
        )
        if wo.created_by:
            Notification.objects.create(
                recipient=wo.created_by,
                notification_type="repair_completed" if next_status == "closed" else "work_order_update",
                title=f"Work order {wo.order_number}: {next_status.replace('_', ' ').title()}",
                message=f"{wo.title} on {wo.road.name} updated to {next_status.replace('_', ' ')}.",
                link_url="/app/maintenance",
                severity="info",
            )
        return Response(WorkOrderSerializer(wo).data)

    @action(detail=True, methods=["post"], permission_classes=[IsMaintenanceParticipant])
    def upload_evidence(self, request, pk=None):
        wo = self.get_object()
        photo = request.FILES.get("photo")
        if not photo:
            return Response({"detail": "Photo file required."}, status=status.HTTP_400_BAD_REQUEST)
        ev = RepairEvidence.objects.create(
            work_order=wo,
            stage=request.data.get("stage", "after"),
            photo=photo,
            caption=request.data.get("caption", ""),
            uploaded_by=request.user,
        )
        return Response(RepairEvidenceSerializer(ev, context={"request": request}).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"])
    def overdue(self, request):
        """List open work orders past their target completion date for SLA escalation."""
        today = timezone.now().date()
        qs = self.get_queryset().exclude(status="closed").filter(target_completion_date__lt=today)
        return Response(
            {
                "as_of": str(today),
                "overdue_count": qs.count(),
                "results": WorkOrderSerializer(qs, many=True).data,
            }
        )
