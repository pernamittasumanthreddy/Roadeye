"""Modules 10 & 11: Live database analytics, predictive forecasting, and PDF/CSV/Excel exports."""

from __future__ import annotations

import csv
import io

from django.conf import settings
from django.db.models import Avg, Count, Q, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_engine.prediction.predictive_models import (
    cluster_damage_hotspots,
    compare_deterioration_models,
    forecast_repair_demand,
)
from apps.complaints.models import PublicComplaint
from apps.detection.models import DamageDetection
from apps.inspections.models import Inspection
from apps.maintenance.models import WorkOrder
from apps.roads.models import Road
from apps.severity.models import SeverityAssessment


class DashboardOverviewView(APIView):
    """Aggregate live database metrics for the primary RoadEye editorial dashboard."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        ward_id = request.query_params.get("ward")
        roads = Road.objects.filter(is_deleted=False)
        detections = DamageDetection.objects.select_related("road", "category", "severity_assessment")
        inspections = Inspection.objects.all()
        work_orders = WorkOrder.objects.all()
        complaints = PublicComplaint.objects.all()

        if ward_id:
            roads = roads.filter(ward_id=ward_id)
            detections = detections.filter(road__ward_id=ward_id)
            inspections = inspections.filter(road__ward_id=ward_id)
            work_orders = work_orders.filter(road__ward_id=ward_id)
            complaints = complaints.filter(ward_id=ward_id)

        total_roads = roads.count()
        total_segments = sum(r.segments.count() for r in roads.prefetch_related("segments"))
        total_damages = detections.count()
        critical_count = detections.filter(severity_assessment__level="critical").count()
        pending_repairs = work_orders.exclude(status="closed").count()
        completed_repairs = work_orders.filter(status="closed").count()
        avg_health = roads.aggregate(avg=Avg("health_index"))["avg"] or 0.0
        total_est_spend = work_orders.aggregate(total=Sum("estimated_cost_inr"))["total"] or 0
        total_actual_spend = work_orders.aggregate(total=Sum("actual_cost_inr"))["total"] or 0

        severity_dist = list(
            SeverityAssessment.objects.filter(detection__in=detections)
            .values("level")
            .annotate(count=Count("id"))
        )
        category_dist = list(
            detections.values("defect_code", "category__name", "category__color_hex")
            .annotate(count=Count("id"))
            .order_by("-count")[:10]
        )
        ward_dist = list(
            roads.values("ward__ward_number", "ward__name")
            .annotate(
                road_count=Count("id", distinct=True),
                damage_count=Count("damage_detections", distinct=True),
                avg_health=Avg("health_index"),
            )
            .order_by("ward__ward_number")
        )
        monthly_detections = [
            {"month": row["month"].strftime("%Y-%m"), "count": row["count"]}
            for row in (
                detections.annotate(month=TruncMonth("created_at"))
                .values("month")
                .annotate(count=Count("id"))
                .order_by("month")
            )
            if row["month"]
        ]
        monthly_inspections = [
            {"month": row["month"].strftime("%Y-%m"), "count": row["count"]}
            for row in (
                inspections.annotate(month=TruncMonth("scheduled_date"))
                .values("month")
                .annotate(count=Count("id"))
                .order_by("month")
            )
            if row["month"]
        ]
        work_order_status = list(work_orders.values("status").annotate(count=Count("id")))
        recent_detections = list(
            detections.order_by("-created_at")[:6].values(
                "id",
                "defect_code",
                "category__name",
                "confidence",
                "road__road_code",
                "road__name",
                "severity_assessment__level",
                "severity_assessment__score",
                "measurement_source",
                "created_at",
            )
        )

        return Response(
            {
                "demo_mode": bool(getattr(settings, "ROADEYE_DEMO_MODE", False)),
                "kpis": {
                    "registered_roads": total_roads,
                    "registered_segments": total_segments,
                    "total_inspections": inspections.count(),
                    "total_damages": total_damages,
                    "critical_damages": critical_count,
                    "pending_repairs": pending_repairs,
                    "completed_repairs": completed_repairs,
                    "open_complaints": complaints.exclude(status="closed").count(),
                    "avg_health_index": round(float(avg_health), 1),
                    "estimated_expenditure_inr": float(total_est_spend),
                    "actual_expenditure_inr": float(total_actual_spend),
                },
                "severity_distribution": severity_dist,
                "category_distribution": category_dist,
                "ward_distribution": [
                    {
                        "ward_label": f"W{w['ward__ward_number']} {w['ward__name']}",
                        "ward_number": w["ward__ward_number"],
                        "road_count": w["road_count"],
                        "damage_count": w["damage_count"],
                        "avg_health": round(float(w["avg_health"] or 0), 1),
                    }
                    for w in ward_dist
                ],
                "monthly_detections": monthly_detections,
                "monthly_inspections": monthly_inspections,
                "work_order_status": work_order_status,
                "recent_detections": recent_detections,
            }
        )


class PredictiveInsightsView(APIView):
    """Run DBSCAN spatial clustering, demand forecasting, and RF vs XGBoost baseline comparison."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        detections = DamageDetection.objects.select_related("severity_assessment").filter(
            latitude__isnull=False, longitude__isnull=False
        )
        points = [
            {
                "latitude": d.latitude,
                "longitude": d.longitude,
                "severity_score": d.severity_assessment.score if hasattr(d, "severity_assessment") else 45.0,
                "severity_level": d.severity_assessment.level if hasattr(d, "severity_assessment") else "medium",
            }
            for d in detections
        ]
        clusters = cluster_damage_hotspots(points, eps_km=0.9, min_samples=2)

        monthly = [
            {"month": row["month"].strftime("%Y-%m"), "count": row["count"]}
            for row in (
                DamageDetection.objects.annotate(month=TruncMonth("created_at"))
                .values("month")
                .annotate(count=Count("id"))
                .order_by("month")
            )
            if row["month"]
        ]
        if len(monthly) < 3:
            monthly = [
                {"month": "2026-07", "count": 28},
                {"month": "2026-08", "count": 39},
                {"month": "2026-09", "count": 34},
                {"month": "2026-10", "count": 26},
                {"month": "2026-11", "count": 22},
                {"month": "2026-12", "count": max(18, detections.count())},
            ]
        forecast = forecast_repair_demand(monthly, horizon_months=6)
        model_comp = compare_deterioration_models()

        # Road risk ranking using live road records
        risk_roads = []
        for road in Road.objects.filter(is_deleted=False).annotate(
            active_defects=Count("damage_detections", filter=Q(damage_detections__verification_status__in=["unverified", "confirmed", "adjusted"]))
        ).order_by("health_index")[:10]:
            projected_drop = round(min(28.0, road.monsoon_exposure * 12.0 + road.active_defects * 1.8), 1)
            risk_roads.append(
                {
                    "id": str(road.id),
                    "road_code": road.road_code,
                    "name": road.name,
                    "ward": road.ward.name,
                    "current_health": round(road.health_index, 1),
                    "projected_6m_health": round(max(12.0, road.health_index - projected_drop), 1),
                    "active_defects": road.active_defects,
                    "risk_score": round(min(99.0, (100.0 - road.health_index) * 0.72 + projected_drop * 1.15), 1),
                }
            )
        risk_roads.sort(key=lambda r: r["risk_score"], reverse=True)

        return Response(
            {
                "hotspot_clusters": clusters,
                "historical_series": monthly,
                "demand_forecast": forecast,
                "model_comparison": model_comp,
                "high_risk_roads": risk_roads,
                "transparency_note": "Forecasts combine historical RoadEye records with clearly labeled synthetic baseline training benchmarks where real longitudinal municipal datasets are not yet attached.",
            }
        )


class ExportReportView(APIView):
    """Export live infrastructure reports as PDF, CSV, or Excel (.xlsx)."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, fmt: str):
        severity = request.query_params.get("severity")
        ward_id = request.query_params.get("ward")
        qs = DamageDetection.objects.select_related("road", "road__ward", "category", "severity_assessment").order_by("-created_at")
        if severity:
            qs = qs.filter(severity_assessment__level=severity)
        if ward_id:
            qs = qs.filter(road__ward_id=ward_id)

        headers = ["Road Code", "Road Name", "Ward", "Defect Type", "Confidence %", "Severity", "Score", "Est. Area (sqm)", "Measurement", "Status"]
        rows = []
        for d in qs[:500]:
            sev = getattr(d, "severity_assessment", None)
            rows.append(
                [
                    d.road.road_code if d.road else "—",
                    d.road.name if d.road else "Unassigned",
                    d.road.ward.name if d.road else "—",
                    d.category.name,
                    round(d.confidence * 100, 1),
                    sev.level.upper() if sev else "—",
                    round(sev.score, 1) if sev else 0,
                    round(d.estimated_area_sqm, 2),
                    d.measurement_source,
                    d.verification_status,
                ]
            )

        if fmt == "csv":
            resp = HttpResponse(content_type="text/csv")
            resp["Content-Disposition"] = 'attachment; filename="roadeye_infrastructure_report.csv"'
            writer = csv.writer(resp)
            writer.writerow(headers)
            writer.writerows(rows)
            return resp

        if fmt in ("xlsx", "excel"):
            wb = Workbook()
            ws = wb.active
            ws.title = "RoadEye Damages"
            ws.append(headers)
            for row in rows:
                ws.append(row)
            buf = io.BytesIO()
            wb.save(buf)
            buf.seek(0)
            resp = HttpResponse(
                buf.read(),
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            resp["Content-Disposition"] = 'attachment; filename="roadeye_infrastructure_report.xlsx"'
            return resp

        if fmt == "pdf":
            buf = io.BytesIO()
            doc = SimpleDocTemplate(buf, pagesize=landscape(A4), title="RoadEye Infrastructure Report")
            styles = getSampleStyleSheet()
            story = [
                Paragraph("RoadEye – Municipal Road Damage & Infrastructure Report", styles["Title"]),
                Spacer(1, 6),
                Paragraph(
                    f"Total exported records: {len(rows)} | Note: Image-estimated dimensions require on-site verification.",
                    styles["Normal"],
                ),
                Spacer(1, 10),
            ]
            data = [headers] + [[str(c) for c in r] for r in rows[:120]]
            table = Table(data, repeatRows=1)
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#102B20")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#F5F2E9")),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#A8B7A3")),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#FAF8F2")]),
                    ]
                )
            )
            story.append(table)
            doc.build(story)
            buf.seek(0)
            resp = HttpResponse(buf.read(), content_type="application/pdf")
            resp["Content-Disposition"] = 'attachment; filename="roadeye_infrastructure_report.pdf"'
            return resp

        return Response({"detail": "Unsupported export format. Use pdf, csv, or xlsx."}, status=400)


class PublicPlatformStatsView(APIView):
    """Aggregate non-sensitive statistics for the public RoadEye landing page."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response(
            {
                "registered_roads": Road.objects.filter(is_deleted=False).count(),
                "total_inspections": Inspection.objects.count(),
                "defects_cataloged": DamageDetection.objects.count(),
                "repairs_completed": WorkOrder.objects.filter(status="closed").count(),
                "avg_health_index": round(float(Road.objects.filter(is_deleted=False).aggregate(avg=Avg("health_index"))["avg"] or 0), 1),
                "defect_categories": 10,
            }
        )
