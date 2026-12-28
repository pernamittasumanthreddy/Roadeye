from rest_framework import serializers

from apps.roads.models import Road, RoadConditionHistory, RoadSegment


class RoadConditionHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = RoadConditionHistory
        fields = ["id", "road", "recorded_date", "health_index", "defect_count", "critical_defect_count", "notes"]


class RoadSegmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoadSegment
        fields = [
            "id",
            "road",
            "segment_code",
            "label",
            "start_chainage_km",
            "end_chainage_km",
            "center_latitude",
            "center_longitude",
            "condition_score",
            "last_inspected_at",
        ]


class RoadSerializer(serializers.ModelSerializer):
    ward_name = serializers.CharField(source="ward.name", read_only=True)
    ward_number = serializers.IntegerField(source="ward.ward_number", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True, default="")
    segment_count = serializers.IntegerField(source="segments.count", read_only=True)
    damage_count = serializers.SerializerMethodField()

    class Meta:
        model = Road
        fields = [
            "id",
            "road_code",
            "name",
            "category",
            "surface_type",
            "municipality",
            "ward",
            "ward_name",
            "ward_number",
            "department",
            "department_name",
            "locality",
            "length_km",
            "width_meters",
            "lanes",
            "construction_year",
            "last_maintenance_date",
            "daily_traffic_estimate",
            "near_critical_infra",
            "critical_infra_note",
            "health_index",
            "monsoon_exposure",
            "start_latitude",
            "start_longitude",
            "end_latitude",
            "end_longitude",
            "geometry_geojson",
            "segment_count",
            "damage_count",
            "created_at",
            "updated_at",
        ]

    def get_damage_count(self, obj) -> int:
        return getattr(obj, "annotated_damage_count", obj.damage_detections.count())


class RoadDetailSerializer(RoadSerializer):
    segments = RoadSegmentSerializer(many=True, read_only=True)
    condition_history = RoadConditionHistorySerializer(many=True, read_only=True)

    class Meta(RoadSerializer.Meta):
        fields = RoadSerializer.Meta.fields + ["segments", "condition_history"]
