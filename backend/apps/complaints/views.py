"""Public citizen portal + internal complaint management API (zero admin info leaks on public routes)."""

from __future__ import annotations

import uuid

from django.utils import timezone
from rapidfuzz import fuzz
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from utilities.permissions import IsEngineeringOrReadOnly

from apps.complaints.models import PublicComplaint


class PublicComplaintSubmitSerializer(serializers.ModelSerializer):
    class Meta:
        model = PublicComplaint
        fields = [
            "id",
            "tracking_number",
            "reporter_name",
            "reporter_email",
            "reporter_phone",
            "road",
            "ward",
            "category_label",
            "title",
            "description",
            "landmark",
            "latitude",
            "longitude",
            "photo",
            "status",
            "possible_duplicate_of",
            "created_at",
        ]
        read_only_fields = ["id", "tracking_number", "status", "possible_duplicate_of", "created_at"]


class PublicComplaintTrackSerializer(serializers.ModelSerializer):
    ward_name = serializers.CharField(source="ward.name", read_only=True, default="")
    road_name = serializers.CharField(source="road.name", read_only=True, default="")

    class Meta:
        model = PublicComplaint
        fields = [
            "tracking_number",
            "title",
            "category_label",
            "landmark",
            "ward_name",
            "road_name",
            "status",
            "public_response_note",
            "feedback_rating",
            "feedback_comment",
            "created_at",
            "updated_at",
        ]


class PublicComplaintAdminSerializer(serializers.ModelSerializer):
    ward_name = serializers.CharField(source="ward.name", read_only=True, default="")
    road_name = serializers.CharField(source="road.name", read_only=True, default="")
    duplicate_tracking = serializers.CharField(source="possible_duplicate_of.tracking_number", read_only=True, default="")

    class Meta:
        model = PublicComplaint
        fields = [
            "id",
            "tracking_number",
            "reporter_name",
            "reporter_email",
            "reporter_phone",
            "road",
            "road_name",
            "ward",
            "ward_name",
            "category_label",
            "title",
            "description",
            "landmark",
            "latitude",
            "longitude",
            "photo",
            "status",
            "possible_duplicate_of",
            "duplicate_tracking",
            "public_response_note",
            "feedback_rating",
            "feedback_comment",
            "linked_work_order",
            "created_at",
            "updated_at",
        ]


class PublicComplaintCreateView(APIView):
    permission_classes = [permissions.AllowAny]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request):
        serializer = PublicComplaintSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        tracking = f"RDE-{timezone.now().year}-{str(uuid.uuid4())[:6].upper()}"

        # Duplicate detection via fuzzy title/landmark match + geo proximity
        title_in = serializer.validated_data["title"]
        landmark_in = serializer.validated_data.get("landmark", "")
        lat_in = serializer.validated_data.get("latitude")
        lng_in = serializer.validated_data.get("longitude")
        dup = None
        for prior in PublicComplaint.objects.exclude(status="closed").order_by("-created_at")[:60]:
            text_score = fuzz.token_set_ratio(f"{title_in} {landmark_in}", f"{prior.title} {prior.landmark}")
            near = False
            if lat_in is not None and lng_in is not None and prior.latitude is not None and prior.longitude is not None:
                near = abs(lat_in - prior.latitude) < 0.003 and abs(lng_in - prior.longitude) < 0.003
            if text_score >= 82 or (near and text_score >= 60):
                dup = prior
                break

        complaint = serializer.save(
            tracking_number=tracking,
            reporter=request.user if request.user.is_authenticated else None,
            possible_duplicate_of=dup,
        )
        data = PublicComplaintSubmitSerializer(complaint, context={"request": request}).data
        data["duplicate_notice"] = (
            f"A similar active report ({dup.tracking_number}) already exists nearby; your report has been linked for verification."
            if dup
            else ""
        )
        return Response(data, status=status.HTTP_201_CREATED)


class PublicComplaintTrackView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, tracking_number: str):
        complaint = PublicComplaint.objects.filter(tracking_number__iexact=tracking_number.strip()).select_related("ward", "road").first()
        if not complaint:
            return Response({"detail": "No complaint found with that tracking ID."}, status=status.HTTP_404_NOT_FOUND)
        return Response(PublicComplaintTrackSerializer(complaint).data)

    def post(self, request, tracking_number: str):
        """Allow citizen feedback submission after repair resolution."""
        complaint = PublicComplaint.objects.filter(tracking_number__iexact=tracking_number.strip()).first()
        if not complaint:
            return Response({"detail": "Complaint not found."}, status=status.HTTP_404_NOT_FOUND)
        rating = request.data.get("rating")
        if rating is None or not (1 <= int(rating) <= 5):
            return Response({"detail": "Rating must be between 1 and 5."}, status=status.HTTP_400_BAD_REQUEST)
        complaint.feedback_rating = int(rating)
        complaint.feedback_comment = str(request.data.get("comment", ""))[:500]
        complaint.save(update_fields=["feedback_rating", "feedback_comment"])
        return Response(PublicComplaintTrackSerializer(complaint).data)


class ComplaintViewSet(viewsets.ModelViewSet):
    queryset = PublicComplaint.objects.select_related("ward", "road", "possible_duplicate_of").all()
    serializer_class = PublicComplaintAdminSerializer
    permission_classes = [IsEngineeringOrReadOnly]
    filterset_fields = ["status", "ward", "category_label"]
    search_fields = ["tracking_number", "title", "landmark", "reporter_name"]

    @action(detail=True, methods=["post"])
    def update_status(self, request, pk=None):
        complaint = self.get_object()
        next_status = request.data.get("status")
        valid = {c[0] for c in PublicComplaint.STATUS_CHOICES}
        if next_status not in valid:
            return Response({"detail": "Invalid status."}, status=status.HTTP_400_BAD_REQUEST)
        complaint.status = next_status
        if "public_response_note" in request.data:
            complaint.public_response_note = request.data["public_response_note"]
        complaint.save()
        return Response(PublicComplaintAdminSerializer(complaint).data)

    @action(detail=False, methods=["get"])
    def sla_summary(self, request):
        """Return active complaint SLA breakdown by status and age > 7 days."""
        cutoff = timezone.now() - timezone.timedelta(days=7)
        qs = self.get_queryset()
        open_qs = qs.exclude(status__in=["resolved", "closed"])
        return Response(
            {
                "total": qs.count(),
                "open": open_qs.count(),
                "aged_over_7_days": open_qs.filter(created_at__lt=cutoff).count(),
                "duplicates_flagged": qs.filter(possible_duplicate_of__isnull=False).count(),
                "resolved_or_closed": qs.filter(status__in=["resolved", "closed"]).count(),
            }
        )
