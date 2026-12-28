"""Road registry API and local GeoJSON feature collection endpoint."""

from __future__ import annotations

from django.db.models import Avg, Count
from django.utils import timezone
from rest_framework import permissions, status, viewsets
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
from apps.roads.services import haversine_km, import_roads_from_csv, recalculate_road_health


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

    @action(detail=True, methods=["post"], permission_classes=[IsEngineeringOrReadOnly])
    def recalculate_health(self, request, pk=None):
        """Recompute Road Health Index from active/verified detections and log condition history."""
        road = self.get_object()
        return Response(recalculate_road_health(road, record_history=True))

    @action(detail=False, methods=["get"])
    def nearby(self, request):
        """Find registered corridors within radius_km of (lat, lng) using haversine distance."""
        try:
            lat = float(request.query_params["lat"])
            lng = float(request.query_params["lng"])
            radius_km = max(0.1, min(50.0, float(request.query_params.get("radius_km", 3.0))))
        except (KeyError, ValueError):
            return Response({"detail": "Provide numeric lat and lng query parameters."}, status=status.HTTP_400_BAD_REQUEST)

        results = []
        for road in self.get_queryset():
            mid_lat = (road.start_latitude + road.end_latitude) / 2.0
            mid_lng = (road.start_longitude + road.end_longitude) / 2.0
            dist = haversine_km(lat, lng, mid_lat, mid_lng)
            if dist <= radius_km:
                results.append(
                    {
                        "id": str(road.id),
                        "road_code": road.road_code,
                        "name": road.name,
                        "ward_name": road.ward.name,
                        "health_index": round(road.health_index, 1),
                        "distance_km": round(dist, 3),
                    }
                )
        results.sort(key=lambda r: r["distance_km"])
        return Response({"radius_km": radius_km, "count": len(results), "results": results})

    @action(detail=False, methods=["get"])
    def ward_summary(self, request):
        """Summarize corridor counts, total length, and average health by ward."""
        summary = list(
            self.get_queryset()
            .values("ward__ward_number", "ward__name", "ward__zone")
            .annotate(
                road_count=Count("id", distinct=True),
                avg_health=Avg("health_index"),
                defect_count=Count("damage_detections", distinct=True),
            )
            .order_by("ward__ward_number")
        )
        return Response(
            [
                {
                    "ward_number": row["ward__ward_number"],
                    "ward_name": row["ward__name"],
                    "zone": row["ward__zone"],
                    "road_count": row["road_count"],
                    "defect_count": row["defect_count"],
                    "avg_health": round(float(row["avg_health"] or 0.0), 1),
                }
                for row in summary
            ]
        )

    @action(detail=False, methods=["post"], permission_classes=[IsEngineeringOrReadOnly])
    def import_csv(self, request):
        """Validate or bulk-import roads from an uploaded UTF-8 CSV file."""
        upload = request.FILES.get("file")
        if not upload:
            return Response({"detail": "Upload a CSV file using the 'file' field."}, status=status.HTTP_400_BAD_REQUEST)
        dry_run = str(request.data.get("dry_run", "true")).lower() not in ("0", "false", "no")
        text = upload.read().decode("utf-8", errors="replace")
        result = import_roads_from_csv(text, dry_run=dry_run)
        return Response(result, status=status.HTTP_200_OK if result["ok"] else status.HTTP_400_BAD_REQUEST)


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
