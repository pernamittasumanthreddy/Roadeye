"""Road registry API and local GeoJSON feature collection endpoint."""

from __future__ import annotations

from django.db.models import Count
from django.utils import timezone
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from utilities.permissions import IsEngineeringOrReadOnly

from apps.roads.models import Road, RoadConditionHistory, RoadSegment
from apps.roads.serializers import (
    RoadConditionHistorySerializer,
    RoadDetailSerializer,
    RoadSegmentSerializer,
    RoadSerializer,
)


class RoadViewSet(viewsets.ModelViewSet):
    serializer_class = RoadSerializer
    permission_classes = [IsEngineeringOrReadOnly]
    filterset_fields = ["ward", "category", "surface_type", "department", "near_critical_infra"]
    search_fields = ["road_code", "name", "locality", "ward__name"]
    ordering_fields = ["road_code", "name", "health_index", "length_km", "construction_year", "daily_traffic_estimate"]

    def get_queryset(self):
        return (
            Road.objects.filter(is_deleted=False)
            .select_related("ward", "department", "municipality")
            .annotate(annotated_damage_count=Count("damage_detections"))
        )

    def get_serializer_class(self):
        if self.action == "retrieve":
            return RoadDetailSerializer
        return RoadSerializer

    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.deleted_at = timezone.now()
        instance.save(update_fields=["is_deleted", "deleted_at"])

    @action(detail=False, methods=["get"], permission_classes=[permissions.AllowAny])
    def geojson(self, request):
        """Serve locally managed road geometries as RFC 7946 GeoJSON for offline-friendly Leaflet maps."""
        roads = self.get_queryset()
        features = []
        for road in roads:
            geom = road.geometry_geojson or {
                "type": "LineString",
                "coordinates": [
                    [road.start_longitude, road.start_latitude],
                    [road.end_longitude, road.end_latitude],
                ],
            }
            features.append(
                {
                    "type": "Feature",
                    "geometry": geom,
                    "properties": {
                        "id": str(road.id),
                        "road_code": road.road_code,
                        "name": road.name,
                        "category": road.category,
                        "ward_number": road.ward.ward_number,
                        "ward_name": road.ward.name,
                        "health_index": round(road.health_index, 1),
                        "damage_count": road.annotated_damage_count,
                        "length_km": road.length_km,
                        "near_critical_infra": road.near_critical_infra,
                    },
                }
            )
        return Response({"type": "FeatureCollection", "features": features})


class RoadSegmentViewSet(viewsets.ModelViewSet):
    queryset = RoadSegment.objects.select_related("road").all()
    serializer_class = RoadSegmentSerializer
    permission_classes = [IsEngineeringOrReadOnly]
    filterset_fields = ["road"]


class RoadConditionHistoryViewSet(viewsets.ModelViewSet):
    queryset = RoadConditionHistory.objects.select_related("road").all()
    serializer_class = RoadConditionHistorySerializer
    permission_classes = [IsEngineeringOrReadOnly]
    filterset_fields = ["road"]
