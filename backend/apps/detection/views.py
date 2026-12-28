"""Detection Studio API: single/batch image & video analysis, verification, and exports."""

from __future__ import annotations

import csv
import io
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.http import HttpResponse
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView
from utilities.base import validate_image_upload, validate_video_upload
from utilities.permissions import IsFieldOrAbove
from utilities.security import verify_image_magic_bytes

from ai_engine.constants import DEFECT_CLASSES
from ai_engine.inference.service import RoadEyeInferenceService
from ai_engine.preprocessing.image_pipeline import extract_video_frames, hamming_distance_hex
from apps.accounts.models import User
from apps.detection.models import DamageCategory, DamageDetection, DetectionJob, InspectionImage
from apps.detection.serializers import (
    DamageCategorySerializer,
    DamageDetectionSerializer,
    DetectionJobSerializer,
)
from apps.notifications.models import Notification
from apps.roads.models import Road
from apps.severity.models import SeverityAssessment, evaluate_severity


def _ensure_category(code: str) -> DamageCategory:
    spec = DEFECT_CLASSES.get(code, DEFECT_CLASSES["other_defect"])
    cat, _ = DamageCategory.objects.get_or_create(
        code=spec.code,
        defaults={
            "name": spec.name,
            "short_label": spec.short_label,
            "description": spec.description,
            "base_severity_weight": spec.base_severity_weight,
        },
    )
    return cat


def run_image_analysis(
    uploaded_file,
    user,
    job: DetectionJob,
    road: Road | None,
    confidence_threshold: float,
    latitude: float | None = None,
    longitude: float | None = None,
    frame_timestamp_sec: float | None = None,
) -> InspectionImage:
    service = RoadEyeInferenceService(
        weights_path=getattr(settings, "ROADEYE_YOLO_WEIGHTS_PATH", None) or None,
        confidence_threshold=confidence_threshold,
    )
    raw_bytes = uploaded_file.read()
    verify_image_magic_bytes(raw_bytes)
    output, enhanced_jpg, annotated_jpg = service.analyze_image(raw_bytes, confidence_threshold=confidence_threshold)

    # Duplicate check against recent uploads using perceptual dHash Hamming distance <= 6
    duplicate_of = None
    for prior in InspectionImage.objects.exclude(perceptual_hash="").order_by("-created_at")[:120]:
        if hamming_distance_hex(output.perceptual_hash, prior.perceptual_hash) <= 6:
            duplicate_of = prior
            break

    img_record = InspectionImage(
        job=job,
        road=road,
        uploaded_by=user if user and user.is_authenticated else None,
        image_width=output.image_width,
        image_height=output.image_height,
        perceptual_hash=output.perceptual_hash,
        is_duplicate_flag=duplicate_of is not None,
        duplicate_of=duplicate_of,
        quality_report=output.quality.to_dict(),
        latitude=latitude if latitude is not None else (road.start_latitude if road else None),
        longitude=longitude if longitude is not None else (road.start_longitude if road else None),
        frame_timestamp_sec=frame_timestamp_sec,
    )
    stem = Path(uploaded_file.name).stem[:40]
    img_record.original_image.save(uploaded_file.name, ContentFile(raw_bytes), save=False)
    img_record.enhanced_image.save(f"{stem}_enhanced.jpg", ContentFile(enhanced_jpg), save=False)
    img_record.annotated_image.save(f"{stem}_annotated.jpg", ContentFile(annotated_jpg), save=False)
    img_record.save()

    road_cat = road.category if road else "arterial"
    prior_defects = road.damage_detections.count() if road else 0
    critical_created = 0

    for d in output.defects:
        cat = _ensure_category(d.defect_class)
        det = DamageDetection.objects.create(
            image=img_record,
            road=road,
            category=cat,
            defect_code=d.defect_class,
            confidence=d.confidence,
            bbox_x=d.bbox_norm[0],
            bbox_y=d.bbox_norm[1],
            bbox_w=d.bbox_norm[2],
            bbox_h=d.bbox_norm[3],
            area_ratio=d.area_ratio,
            estimated_area_sqm=d.estimated_area_sqm,
            estimated_length_m=d.estimated_length_m,
            estimated_width_m=d.estimated_width_m,
            measurement_source="image_estimated",
            polygon_norm=d.polygon,
            evidence_json=d.evidence,
            latitude=img_record.latitude,
            longitude=img_record.longitude,
        )
        sev = evaluate_severity(
            defect_code=d.defect_class,
            confidence=d.confidence,
            estimated_area_sqm=d.estimated_area_sqm,
            road_category=road_cat,
            prior_defect_count=prior_defects,
        )
        SeverityAssessment.objects.create(detection=det, **sev)
        if sev["level"] == "critical":
            critical_created += 1

    # Update job metadata
    job.engine_mode = output.engine_mode
    job.model_name = output.model_name
    job.model_version = output.model_version
    job.notices = list(dict.fromkeys([*(job.notices or []), *output.notices]))
    job.total_images += 1
    job.total_defects += output.total_count
    job.save(update_fields=["engine_mode", "model_name", "model_version", "notices", "total_images", "total_defects"])

    if critical_created > 0:
        recipients = User.objects.filter(role__code__in=["super_admin", "commissioner", "engineer"], is_active=True)[:6]
        road_label = road.name if road else "Unassigned Corridor"
        for recipient in recipients:
            Notification.objects.create(
                recipient=recipient,
                notification_type="critical_damage",
                title=f"Critical damage detected on {road_label}",
                message=f"Detection job '{job.title}' flagged {critical_created} critical defect(s) (image-estimated; pending field verification).",
                link_url="/app/detection",
                severity="critical",
            )
    return img_record


class AnalyzeMediaView(APIView):
    """Upload single image, multiple images, or inspection video and run real local CV analysis."""

    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        files = request.FILES.getlist("images") or ([] if "image" not in request.FILES else [request.FILES["image"]])
        video = request.FILES.get("video")
        if not files and not video:
            return Response({"detail": "Provide at least one image ('image' or 'images') or a 'video' file."}, status=status.HTTP_400_BAD_REQUEST)

        title = request.data.get("title") or ("Video Inspection Run" if video else "Road Surface Analysis")
        conf_thresh = float(request.data.get("confidence_threshold", 0.30))
        conf_thresh = max(0.10, min(0.95, conf_thresh))
        road_id = request.data.get("road")
        road = Road.objects.filter(id=road_id, is_deleted=False).first() if road_id else None
        lat = float(request.data["latitude"]) if request.data.get("latitude") else None
        lng = float(request.data["longitude"]) if request.data.get("longitude") else None

        job = DetectionJob.objects.create(
            title=title[:180],
            source_type="video" if video else ("batch" if len(files) > 1 else "image"),
            status="processing",
            road=road,
            created_by=request.user,
            confidence_threshold=conf_thresh,
        )

        try:
            if video:
                validate_video_upload(video)
                job.video_file.save(video.name, video, save=True)
                with tempfile.TemporaryDirectory() as tmpdir:
                    frames = extract_video_frames(job.video_file.path, tmpdir, interval_seconds=2.0, max_frames=8)
                    for meta in frames:
                        with open(meta["path"], "rb") as fh:
                            content = ContentFile(fh.read(), name=Path(meta["path"]).name)
                            run_image_analysis(
                                content,
                                request.user,
                                job,
                                road,
                                conf_thresh,
                                lat,
                                lng,
                                frame_timestamp_sec=meta["timestamp_seconds"],
                            )
            else:
                for f in files[:12]:
                    validate_image_upload(f)
                    run_image_analysis(f, request.user, job, road, conf_thresh, lat, lng)

            job.status = "completed"
            job.save(update_fields=["status"])
        except Exception as exc:
            job.status = "failed"
            job.error_message = str(exc)
            job.save(update_fields=["status", "error_message"])
            return Response({"detail": f"Analysis failed: {exc}"}, status=status.HTTP_400_BAD_REQUEST)

        job.refresh_from_db()
        return Response(DetectionJobSerializer(job, context={"request": request}).data, status=status.HTTP_201_CREATED)


class EngineInfoView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        svc = RoadEyeInferenceService(weights_path=getattr(settings, "ROADEYE_YOLO_WEIGHTS_PATH", None) or None)
        return Response(svc.metadata())


class DamageCategoryViewSet(viewsets.ModelViewSet):
    queryset = DamageCategory.objects.all()
    serializer_class = DamageCategorySerializer
    permission_classes = [permissions.IsAuthenticated]


class DetectionJobViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DetectionJob.objects.select_related("road", "created_by").prefetch_related("images__detections__severity_assessment", "images__detections__category")
    serializer_class = DetectionJobSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status", "source_type", "road"]

    @action(detail=True, methods=["get"])
    def export_pdf(self, request, pk=None):
        job = self.get_object()
        buf = io.BytesIO()
        doc = SimpleDocTemplate(buf, pagesize=A4, title=f"RoadEye Detection Report - {job.title}")
        styles = getSampleStyleSheet()
        story = [
            Paragraph(f"<b>RoadEye Detection Report:</b> {job.title}", styles["Title"]),
            Spacer(1, 8),
            Paragraph(
                f"Engine: {job.model_name} ({job.engine_mode}) | Status: {job.status.upper()} | "
                f"Images: {job.total_images} | Defects: {job.total_defects}",
                styles["Normal"],
            ),
            Paragraph(
                "<i>Transparency Note: Image-based dimensions are estimates and must be field-verified before billing.</i>",
                styles["Normal"],
            ),
            Spacer(1, 12),
        ]
        rows = [["#", "Defect Type", "Conf.", "Severity", "Est. Area (sqm)", "Status"]]
        idx = 1
        for img in job.images.all():
            for d in img.detections.all():
                sev = getattr(d, "severity_assessment", None)
                rows.append(
                    [
                        str(idx),
                        d.category.name,
                        f"{d.confidence * 100:.0f}%",
                        f"{sev.level.upper()} ({sev.score:.0f})" if sev else "—",
                        f"{d.estimated_area_sqm:.2f}",
                        d.verification_status,
                    ]
                )
                idx += 1
        if len(rows) == 1:
            rows.append(["—", "No defects above configured threshold", "—", "—", "—", "—"])

        table = Table(rows, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102B20")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#F5F2E9")),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#A8B7A3")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FAF8F2")]),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                ]
            )
        )
        story.append(table)
        doc.build(story)
        buf.seek(0)
        resp = HttpResponse(buf.read(), content_type="application/pdf")
        resp["Content-Disposition"] = f'attachment; filename="roadeye_detection_{str(job.id)[:8]}.pdf"'
        return resp

    @action(detail=True, methods=["get"])
    def export_csv(self, request, pk=None):
        job = self.get_object()
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = f'attachment; filename="roadeye_detection_{str(job.id)[:8]}.csv"'
        writer = csv.writer(resp)
        writer.writerow(["job_title", "defect_code", "category", "confidence", "severity_level", "severity_score", "est_area_sqm", "measurement_source", "verification_status"])
        for img in job.images.all():
            for d in img.detections.all():
                sev = getattr(d, "severity_assessment", None)
                writer.writerow([
                    job.title,
                    d.defect_code,
                    d.category.name,
                    round(d.confidence, 4),
                    sev.level if sev else "",
                    sev.score if sev else "",
                    round(d.estimated_area_sqm, 3),
                    d.measurement_source,
                    d.verification_status,
                ])
        return resp


class DamageDetectionViewSet(viewsets.ModelViewSet):
    serializer_class = DamageDetectionSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    filterset_fields = ["defect_code", "road", "verification_status", "severity_assessment__level"]
    search_fields = ["road__name", "road__road_code", "category__name", "defect_code"]

    def get_queryset(self):
        return DamageDetection.objects.select_related(
            "image", "road", "road__ward", "category", "severity_assessment"
        ).all()

    @action(detail=True, methods=["post"], permission_classes=[IsFieldOrAbove])
    def verify(self, request, pk=None):
        det = self.get_object()
        new_status = request.data.get("verification_status", "confirmed")
        if new_status not in {"confirmed", "adjusted", "rejected"}:
            return Response({"detail": "Invalid verification status."}, status=status.HTTP_400_BAD_REQUEST)
        det.verification_status = new_status
        det.verification_notes = request.data.get("notes", "")
        det.verified_by = request.user
        det.verified_at = timezone.now()
        verified_area = request.data.get("verified_area_sqm")
        if verified_area is not None and verified_area != "":
            det.measurement_source = "field_verified"
        det.save()

        # Re-score severity if field-verified measurements supplied
        if verified_area is not None and verified_area != "":
            road_cat = det.road.category if det.road else "arterial"
            prior_cnt = det.road.damage_detections.count() if det.road else 0
            sev_data = evaluate_severity(
                det.defect_code,
                det.confidence,
                det.estimated_area_sqm,
                road_category=road_cat,
                prior_defect_count=prior_cnt,
                verified_area_sqm=float(verified_area),
            )
            SeverityAssessment.objects.update_or_create(
                detection=det,
                defaults={
                    **sev_data,
                    "is_field_verified": True,
                    "verified_area_sqm": float(verified_area),
                    "verified_depth_cm": float(request.data["verified_depth_cm"]) if request.data.get("verified_depth_cm") else None,
                },
            )
        return Response(DamageDetectionSerializer(det, context={"request": request}).data)
