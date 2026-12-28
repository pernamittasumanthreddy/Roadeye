from rest_framework import serializers

from apps.detection.models import DamageCategory, DamageDetection, DetectionJob, InspectionImage
from apps.severity.models import SeverityAssessment


class DamageCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = DamageCategory
        fields = ["id", "code", "name", "short_label", "description", "base_severity_weight", "color_hex", "is_active"]


class SeverityAssessmentInlineSerializer(serializers.ModelSerializer):
    class Meta:
        model = SeverityAssessment
        fields = [
            "id",
            "score",
            "level",
            "area_component",
            "type_component",
            "confidence_component",
            "road_importance_component",
            "history_component",
            "is_field_verified",
            "verified_area_sqm",
            "verified_depth_cm",
            "explanation",
        ]


class DamageDetectionSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    category_color = serializers.CharField(source="category.color_hex", read_only=True)
    road_code = serializers.CharField(source="road.road_code", read_only=True, default="")
    road_name = serializers.CharField(source="road.name", read_only=True, default="")
    ward_name = serializers.CharField(source="road.ward.name", read_only=True, default="")
    severity = SeverityAssessmentInlineSerializer(source="severity_assessment", read_only=True)
    original_image_url = serializers.ImageField(source="image.original_image", read_only=True)
    annotated_image_url = serializers.ImageField(source="image.annotated_image", read_only=True)

    class Meta:
        model = DamageDetection
        fields = [
            "id",
            "image",
            "road",
            "road_code",
            "road_name",
            "ward_name",
            "category",
            "category_name",
            "category_color",
            "defect_code",
            "confidence",
            "bbox_x",
            "bbox_y",
            "bbox_w",
            "bbox_h",
            "area_ratio",
            "estimated_area_sqm",
            "estimated_length_m",
            "estimated_width_m",
            "measurement_source",
            "polygon_norm",
            "evidence_json",
            "latitude",
            "longitude",
            "verification_status",
            "verification_notes",
            "verified_at",
            "severity",
            "original_image_url",
            "annotated_image_url",
            "created_at",
        ]


class InspectionImageSerializer(serializers.ModelSerializer):
    detections = DamageDetectionSerializer(many=True, read_only=True)
    road_name = serializers.CharField(source="road.name", read_only=True, default="")

    class Meta:
        model = InspectionImage
        fields = [
            "id",
            "job",
            "road",
            "road_name",
            "original_image",
            "enhanced_image",
            "annotated_image",
            "image_width",
            "image_height",
            "perceptual_hash",
            "is_duplicate_flag",
            "duplicate_of",
            "quality_report",
            "latitude",
            "longitude",
            "frame_timestamp_sec",
            "detections",
            "created_at",
        ]


class DetectionJobSerializer(serializers.ModelSerializer):
    images = InspectionImageSerializer(many=True, read_only=True)
    road_name = serializers.CharField(source="road.name", read_only=True, default="")
    created_by_name = serializers.CharField(source="created_by.full_name", read_only=True, default="")

    class Meta:
        model = DetectionJob
        fields = [
            "id",
            "title",
            "source_type",
            "status",
            "road",
            "road_name",
            "created_by",
            "created_by_name",
            "engine_mode",
            "model_name",
            "model_version",
            "confidence_threshold",
            "total_images",
            "total_defects",
            "notices",
            "error_message",
            "images",
            "created_at",
        ]
