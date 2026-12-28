"""Idempotent seed command populating RoadEye with realistic Indian municipal demo data."""

from __future__ import annotations

import datetime
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from ai_engine.constants import DEFECT_CLASSES
from ai_engine.inference.service import RoadEyeInferenceService
from ai_engine.prediction.predictive_models import compare_deterioration_models
from apps.accounts.models import Department, Municipality, Role, User, Ward
from apps.audit.models import SystemSetting
from apps.complaints.models import PublicComplaint
from apps.detection.models import DamageCategory, DamageDetection, DetectionJob, InspectionImage
from apps.inspections.models import Inspection
from apps.maintenance.models import Contractor, RepairActivity, WorkOrder, compute_repair_priority
from apps.model_registry.models import AIModel, ModelEvaluation, ModelVersion, TrainingDataset
from apps.notifications.models import Notification
from apps.roads.models import Road, RoadConditionHistory, RoadSegment
from apps.severity.models import SeverityAssessment, evaluate_severity


class Command(BaseCommand):
    help = "Seed RoadEye database with realistic municipal wards, roads, detections, inspections, and work orders."

    def handle(self, *args, **options):
        self.stdout.write("Seeding RoadEye municipal dataset (demo_mode=True)...")

        # 1. Municipality & Departments
        muni, _ = Municipality.objects.get_or_create(
            code="GHMC-DEMO",
            defaults={
                "name": "Greater Hyderabad Municipal Corridor (Demo)",
                "state": "Telangana",
                "city": "Hyderabad",
                "center_latitude": 17.425,
                "center_longitude": 78.415,
            },
        )
        dept_roads, _ = Department.objects.get_or_create(
            municipality=muni,
            code="ROADS-ENG",
            defaults={"name": "Roads & Pavement Engineering", "head_name": "K. Raghavendra Rao", "contact_email": "roads@roadeye.gov.in"},
        )
        dept_maint, _ = Department.objects.get_or_create(
            municipality=muni,
            code="MAINT-OPS",
            defaults={"name": "Urban Maintenance & Rapid Response", "head_name": "S. Meenakshi", "contact_email": "maintenance@roadeye.gov.in"},
        )

        # 2. Roles
        role_defs = [
            ("super_admin", "Super Administrator", "Full platform governance, security, and settings"),
            ("commissioner", "Municipal Commissioner", "Executive oversight, approvals, and ward KPIs"),
            ("engineer", "Road Maintenance Engineer", "Verification, severity reviews, and work-order approvals"),
            ("inspector", "Field Inspector", "On-site evidence uploads and inspection checklists"),
            ("supervisor", "Department Supervisor", "Contractor coordination and SLA tracking"),
            ("contractor", "Maintenance Contractor", "Execution updates and repair proof submission"),
            ("analytics", "Analytical & Reporting Officer", "Forecasting, dashboards, and statutory exports"),
            ("citizen", "Public Complaint User", "Public road hazard reporting and tracking"),
        ]
        roles = {}
        for code, name, desc in role_defs:
            role, _ = Role.objects.get_or_create(code=code, defaults={"name": name, "description": desc})
            roles[code] = role

        # 3. Demo Users (all 8 roles)
        user_defs = [
            ("admin@roadeye.gov.in", "Aarav Deshmukh", "super_admin", dept_roads, "EMP-1001", True),
            ("commissioner@roadeye.gov.in", "Priya Narayanan", "commissioner", dept_roads, "EMP-1002", False),
            ("engineer@roadeye.gov.in", "Vikramaditya Reddy", "engineer", dept_roads, "EMP-2014", False),
            ("inspector@roadeye.gov.in", "Ananya Kulkarni", "inspector", dept_maint, "EMP-3042", False),
            ("supervisor@roadeye.gov.in", "Rajeshwar Nair", "supervisor", dept_maint, "EMP-2088", False),
            ("contractor@roadeye.gov.in", "Deccan Infra Works", "contractor", dept_maint, "CTR-019", False),
            ("analytics@roadeye.gov.in", "Siddharth Iyer", "analytics", dept_roads, "EMP-4012", False),
            ("citizen@roadeye.gov.in", "Kavya Menon", "citizen", None, "", False),
        ]
        users = {}
        for email, full_name, rcode, dept, emp_id, is_super in user_defs:
            u, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "full_name": full_name,
                    "role": roles[rcode],
                    "department": dept,
                    "municipality": muni,
                    "employee_id": emp_id,
                    "is_staff": is_super,
                    "is_superuser": is_super,
                },
            )
            if created:
                u.set_password("RoadEye@2026!")
                u.save()
            users[rcode] = u

        # 4. Wards (local coordinates for offline-friendly Leaflet mapping)
        ward_defs = [
            (12, "Banjara Hills", "Central Zone", 17.4156, 78.4347, 118000),
            (14, "Jubilee Hills", "West Zone", 17.4312, 78.4071, 102000),
            (22, "Madhapur", "Serilingampally", 17.4486, 78.3908, 146000),
            (25, "Gachibowli", "West Zone", 17.4401, 78.3489, 134000),
            (31, "Ameerpet", "Central Zone", 17.4375, 78.4483, 152000),
            (38, "Begumpet", "North Zone", 17.4447, 78.4628, 110000),
        ]
        wards = {}
        for num, name, zone, lat, lng, pop in ward_defs:
            w, _ = Ward.objects.get_or_create(
                municipality=muni,
                ward_number=num,
                defaults={"name": name, "zone": zone, "center_latitude": lat, "center_longitude": lng, "population_estimate": pop},
            )
            wards[num] = w

        # 5. Damage Categories (10 configurable classes)
        palette = {
            "pothole": "#C8794B",
            "alligator_crack": "#A64B2A",
            "waterlogging": "#5B6E58",
            "edge_damage": "#8E5A3C",
            "uneven_surface": "#6D7F68",
            "surface_deterioration": "#B76D45",
            "longitudinal_crack": "#9B6240",
            "transverse_crack": "#C28A5B",
            "other_defect": "#686E68",
            "damaged_marking": "#A8B7A3",
        }
        cats = {}
        for code, spec in DEFECT_CLASSES.items():
            cat, _ = DamageCategory.objects.get_or_create(
                code=code,
                defaults={
                    "name": spec.name,
                    "short_label": spec.short_label,
                    "description": spec.description,
                    "base_severity_weight": spec.base_severity_weight,
                    "color_hex": palette.get(code, "#C8794B"),
                },
            )
            cats[code] = cat

        # 6. Roads & Segments
        road_defs = [
            ("RD-W12-001", "Road No. 12 Banjara Hills Arterial", "arterial", "bituminous", 12, 3.8, 14.0, 4, 2017, 28000, True, "General Hospital Junction", 58.4, 0.72, 17.4125, 78.4265, 17.4192, 78.4442),
            ("RD-W14-002", "Jubilee Hills Check Post Corridor", "arterial", "bituminous", 14, 4.2, 16.0, 4, 2018, 34000, True, "Metro Interchange & School Zone", 64.2, 0.65, 17.4285, 78.3970, 17.4342, 78.4165),
            ("RD-W22-003", "Hitech City – Madhapur Main Road", "sub_arterial", "concrete", 22, 3.1, 12.0, 4, 2020, 42000, True, "Cyber Towers Hospital Lane", 76.5, 0.48, 17.4458, 78.3782, 17.4524, 78.4005),
            ("RD-W25-004", "Gachibowli ORR Service Link", "state_highway", "bituminous", 25, 5.4, 18.0, 6, 2016, 48000, True, "Emergency Fire Station Approach", 49.8, 0.84, 17.4335, 78.3385, 17.4472, 78.3612),
            ("RD-W31-005", "Ameerpet Metro Spine", "arterial", "bituminous", 31, 2.6, 14.0, 4, 2015, 39000, True, "Primary Transit Terminal", 53.1, 0.78, 17.4340, 78.4398, 17.4418, 78.4562),
            ("RD-W38-006", "Begumpet Airport Approach", "national_highway", "composite", 38, 4.6, 20.0, 6, 2019, 44000, False, "", 81.4, 0.42, 17.4412, 78.4520, 17.4488, 78.4745),
            ("RD-W12-007", "Masab Tank Collector Avenue", "collector", "bituminous", 12, 1.9, 9.0, 2, 2014, 16000, True, "Government Junior College", 61.7, 0.70, 17.4050, 78.4410, 17.4125, 78.4508),
            ("RD-W22-008", "Kavuri Hills Link Street", "collector", "bituminous", 22, 2.2, 8.5, 2, 2019, 14000, False, "", 74.0, 0.55, 17.4375, 78.3920, 17.4445, 78.4015),
            ("RD-W25-009", "Financial District Crossway", "sub_arterial", "concrete", 25, 3.6, 14.0, 4, 2021, 26000, False, "", 87.2, 0.34, 17.4205, 78.3420, 17.4285, 78.3568),
            ("RD-W31-010", "SR Nagar Residential Loop", "local", "interlocking", 31, 1.4, 7.0, 2, 2016, 7500, False, "", 68.5, 0.60, 17.4440, 78.4415, 17.4495, 78.4490),
        ]
        roads = {}
        today = datetime.date.today()
        for rcode, name, cat, surf, wnum, length, width, lanes, cyr, traffic, crit, cnote, health, monsoon, slat, slng, elat, elng in road_defs:
            road, created = Road.objects.get_or_create(
                road_code=rcode,
                defaults={
                    "name": name,
                    "category": cat,
                    "surface_type": surf,
                    "municipality": muni,
                    "ward": wards[wnum],
                    "department": dept_roads,
                    "locality": wards[wnum].name,
                    "length_km": length,
                    "width_meters": width,
                    "lanes": lanes,
                    "construction_year": cyr,
                    "last_maintenance_date": today - datetime.timedelta(days=int((100 - health) * 9 + 45)),
                    "daily_traffic_estimate": traffic,
                    "near_critical_infra": crit,
                    "critical_infra_note": cnote,
                    "health_index": health,
                    "monsoon_exposure": monsoon,
                    "start_latitude": slat,
                    "start_longitude": slng,
                    "end_latitude": elat,
                    "end_longitude": elng,
                    "geometry_geojson": {
                        "type": "LineString",
                        "coordinates": [
                            [slng, slat],
                            [(slng + elng) / 2, (slat + elat) / 2 + 0.0012],
                            [elng, elat],
                        ],
                    },
                },
            )
            roads[rcode] = road
            if created:
                # Create 2 segments per road
                for idx in range(2):
                    f0, f1 = idx * 0.5, (idx + 1) * 0.5
                    RoadSegment.objects.create(
                        road=road,
                        segment_code=f"{rcode}-S{idx+1}",
                        label=f"Chainage {f0*length:.1f}–{f1*length:.1f} km",
                        start_chainage_km=round(f0 * length, 2),
                        end_chainage_km=round(f1 * length, 2),
                        center_latitude=slat + (elat - slat) * (f0 + 0.25),
                        center_longitude=slng + (elng - slng) * (f0 + 0.25),
                        condition_score=round(max(25.0, min(98.0, health + (4 - idx * 7))), 1),
                    )
                # 6-month historical condition records
                for m_back in range(5, -1, -1):
                    d = today - datetime.timedelta(days=m_back * 30)
                    RoadConditionHistory.objects.create(
                        road=road,
                        recorded_date=d,
                        health_index=round(min(99.0, health + m_back * 2.1), 1),
                        defect_count=max(0, int((100 - health) / 10) - m_back // 2),
                        critical_defect_count=1 if health < 60 and m_back < 2 else 0,
                        notes="Seeded baseline survey record",
                    )

        # 7. Real OpenCV inference on bundled sample road images (only once)
        if not DetectionJob.objects.exists():
            sample_dir = Path(settings.BASE_DIR).parent / "frontend" / "public" / "images"
            sample_specs = [
                ("hero-road-inspection.jpg", "RD-W25-004", "Gachibowli Dusk Corridor Baseline Scan"),
                ("sample-pothole.jpg", "RD-W12-001", "Banjara Hills Pothole Field Frame"),
                ("sample-alligator-crack.jpg", "RD-W31-005", "Ameerpet Fatigue Cracking Sample"),
            ]
            svc = RoadEyeInferenceService(confidence_threshold=0.30)
            for fname, rcode, jtitle in sample_specs:
                fpath = sample_dir / fname
                if not fpath.exists():
                    continue
                road = roads[rcode]
                raw = fpath.read_bytes()
                out, enh_jpg, ann_jpg = svc.analyze_image(raw, confidence_threshold=0.30)
                job = DetectionJob.objects.create(
                    title=jtitle,
                    source_type="image",
                    status="completed",
                    road=road,
                    created_by=users["engineer"],
                    engine_mode=out.engine_mode,
                    model_name=out.model_name,
                    model_version=out.model_version,
                    confidence_threshold=0.30,
                    total_images=1,
                    total_defects=out.total_count,
                    notices=out.notices,
                )
                img_rec = InspectionImage(
                    job=job,
                    road=road,
                    uploaded_by=users["inspector"],
                    image_width=out.image_width,
                    image_height=out.image_height,
                    perceptual_hash=out.perceptual_hash,
                    quality_report=out.quality.to_dict(),
                    latitude=(road.start_latitude + road.end_latitude) / 2,
                    longitude=(road.start_longitude + road.end_longitude) / 2,
                )
                img_rec.original_image.save(fname, ContentFile(raw), save=False)
                img_rec.enhanced_image.save(f"enh_{fname}", ContentFile(enh_jpg), save=False)
                img_rec.annotated_image.save(f"ann_{fname}", ContentFile(ann_jpg), save=False)
                img_rec.save()

                for d in out.defects:
                    det = DamageDetection.objects.create(
                        image=img_rec,
                        road=road,
                        category=cats[d.defect_class],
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
                        latitude=img_rec.latitude,
                        longitude=img_rec.longitude,
                        verification_status="confirmed" if d.confidence >= 0.72 else "unverified",
                    )
                    sev = evaluate_severity(
                        d.defect_class, d.confidence, d.estimated_area_sqm, road_category=road.category, prior_defect_count=3
                    )
                    SeverityAssessment.objects.create(detection=det, **sev)

            # Seed additional geocoded historical records linked to the first uploaded image so maps/charts feel rich
            first_img = InspectionImage.objects.first()
            if first_img:
                extra_defects = [
                    ("RD-W25-004", "pothole", 0.89, 1.45, 17.4375, 78.3452, "confirmed", 30),
                    ("RD-W25-004", "waterlogging", 0.78, 3.10, 17.4410, 78.3510, "confirmed", 25),
                    ("RD-W25-004", "alligator_crack", 0.84, 2.60, 17.4435, 78.3550, "unverified", 18),
                    ("RD-W12-001", "pothole", 0.91, 1.65, 17.4150, 78.4310, "confirmed", 14),
                    ("RD-W12-001", "edge_damage", 0.74, 1.10, 17.4172, 78.4368, "unverified", 52),
                    ("RD-W14-002", "longitudinal_crack", 0.81, 0.95, 17.4305, 78.4045, "confirmed", 64),
                    ("RD-W14-002", "damaged_marking", 0.86, 1.20, 17.4322, 78.4102, "confirmed", 72),
                    ("RD-W22-003", "transverse_crack", 0.77, 0.85, 17.4492, 78.3878, "confirmed", 90),
                    ("RD-W31-005", "pothole", 0.88, 1.80, 17.4372, 78.4455, "confirmed", 8),
                    ("RD-W31-005", "surface_deterioration", 0.73, 2.10, 17.4391, 78.4502, "unverified", 42),
                    ("RD-W38-006", "damaged_marking", 0.79, 0.65, 17.4452, 78.4632, "confirmed", 110),
                    ("RD-W12-007", "uneven_surface", 0.75, 1.40, 17.4088, 78.4455, "unverified", 38),
                ]
                for rcode, dcode, conf, area, lat, lng, vstat, days_ago in extra_defects:
                    road = roads[rcode]
                    det = DamageDetection.objects.create(
                        image=first_img,
                        road=road,
                        category=cats[dcode],
                        defect_code=dcode,
                        confidence=conf,
                        bbox_x=0.22,
                        bbox_y=0.35,
                        bbox_w=0.38,
                        bbox_h=0.28,
                        area_ratio=0.06,
                        estimated_area_sqm=area,
                        estimated_length_m=round(area ** 0.5 * 1.1, 2),
                        estimated_width_m=round(area ** 0.5 * 0.9, 2),
                        measurement_source="field_verified" if vstat == "confirmed" else "image_estimated",
                        latitude=lat,
                        longitude=lng,
                        verification_status=vstat,
                        verified_by=users["engineer"] if vstat == "confirmed" else None,
                    )
                    DamageDetection.objects.filter(pk=det.pk).update(
                        created_at=timezone.now() - datetime.timedelta(days=days_ago)
                    )
                    sev = evaluate_severity(
                        dcode, conf, area, road_category=road.category, prior_defect_count=4, verified_area_sqm=area if vstat == "confirmed" else None
                    )
                    SeverityAssessment.objects.create(detection=det, is_field_verified=(vstat == "confirmed"), verified_area_sqm=area if vstat == "confirmed" else None, **sev)

        # 8. Contractors & Work Orders
        ctr1, _ = Contractor.objects.get_or_create(
            registration_number="GHMC-CTR-104",
            defaults={"name": "Deccan Infra Works Pvt. Ltd.", "contact_person": "M. Srinivas", "phone": "+91 98480 22104", "email": "contractor@roadeye.gov.in", "specialization": "Hot-Mix Asphalt & Pothole Patching", "rating": 4.4, "active_crews": 4},
        )
        ctr2, _ = Contractor.objects.get_or_create(
            registration_number="GHMC-CTR-219",
            defaults={"name": "Telangana Civic Surfacing LLP", "contact_person": "P. Venkatesh", "phone": "+91 98490 77812", "email": "ops@tcsurfacing.example", "specialization": "Micro-surfacing & Thermoplastic Marking", "rating": 4.1, "active_crews": 3},
        )

        wo_defs = [
            ("WO-2026-1001", "Emergency pothole & sub-base repair near ORR link", "RD-W25-004", ctr1, "in_progress", 86.0, 245000, None, ["Bituminous Macadam (4.2t)", "VG-30 Bitumen", "Compactor Roller"]),
            ("WO-2026-1002", "Banjara Hills Road 12 crater restoration", "RD-W12-001", ctr1, "approved", 82.0, 185000, None, ["Cold Mix Bags (65)", "Tack Coat Emulsion"]),
            ("WO-2026-1003", "Ameerpet Metro Spine fatigue crack milling", "RD-W31-005", ctr2, "assigned", 74.0, 310000, None, ["Milling Crew", "Dense Bituminous Concrete"]),
            ("WO-2026-1004", "Jubilee Hills zebra & lane striping renewal", "RD-W14-002", ctr2, "closed", 41.0, 92000, 88400, ["Thermoplastic White Paint (120kg)", "Glass Beads"]),
            ("WO-2026-1005", "Begumpet shoulder drainage & edge patch", "RD-W38-006", ctr1, "qa_review", 52.0, 134000, 129500, ["Crushed Aggregate Base", "Kerb Stone Units"]),
            ("WO-2026-1006", "Masab Tank collector leveling course", "RD-W12-007", ctr2, "verified", 60.0, 165000, None, ["Semi-Dense Bituminous Concrete"]),
        ]
        for order_no, title, rcode, ctr, st, sev, est, act, mats in wo_defs:
            road = roads[rcode]
            prio = compute_repair_priority(sev, road.daily_traffic_estimate, road.near_critical_infra, open_complaints=2, recurrence_count=3, delay_days=14)
            wo, created = WorkOrder.objects.get_or_create(
                order_number=order_no,
                defaults={
                    "title": title,
                    "road": road,
                    "contractor": ctr,
                    "created_by": users["engineer"],
                    "assigned_team": f"{ctr.name.split()[0]} Rapid Crew",
                    "status": st,
                    "estimated_cost_inr": est,
                    "actual_cost_inr": act,
                    "materials_required": mats,
                    "target_completion_date": today + datetime.timedelta(days=10),
                    "completed_at": timezone.now() - datetime.timedelta(days=3) if st == "closed" else None,
                    **prio,
                },
            )
            if created:
                RepairActivity.objects.create(work_order=wo, actor=users["engineer"], status_from="reported", status_to=st, note="Seeded municipal workflow record.")

        # 9. Field Inspections
        ins_defs = [
            ("INS-2026-0101", "RD-W25-004", "in_progress", -1, "Overcast / Damp"),
            ("INS-2026-0102", "RD-W12-001", "verified", -4, "Clear / Dry"),
            ("INS-2026-0103", "RD-W31-005", "submitted", -2, "Clear / Dry"),
            ("INS-2026-0104", "RD-W14-002", "scheduled", 3, "Forecast Clear"),
            ("INS-2026-0105", "RD-W22-003", "closed", -9, "Clear / Dry"),
        ]
        for ref, rcode, st, day_off, weather in ins_defs:
            road = roads[rcode]
            Inspection.objects.get_or_create(
                reference_code=ref,
                defaults={
                    "road": road,
                    "inspector": users["inspector"],
                    "created_by": users["engineer"],
                    "scheduled_date": today + datetime.timedelta(days=day_off),
                    "status": st,
                    "latitude": road.start_latitude,
                    "longitude": road.start_longitude,
                    "weather_condition": weather,
                    "surface_observations": f"Surface condition audit on {road.name}; visual crack mapping & cavity depth verification.",
                    "summary": "Inspection completed per IRC:82 guidelines." if st in ("verified", "closed") else "",
                },
            )

        # 10. Public Complaints
        comp_defs = [
            ("RDE-2026-841201", "Anjali Rao", "RD-W12-001", 12, "Pothole", "Deep pothole outside Care Hospital gate", "Opposite Care Hospital Bus Stop", "assigned"),
            ("RDE-2026-841202", "Karthik Verma", "RD-W25-004", 25, "Waterlogging", "Standing water hiding edge break near ORR ramp", "ORR Exit 19 Service Lane", "under_review"),
            ("RDE-2026-841203", "Meera Nair", "RD-W31-005", 31, "Alligator Crack", "Severe cracked lane affecting two-wheelers", "Ameerpet Pillar 1072", "submitted"),
            ("RDE-2026-841204", "Harish Sharma", "RD-W14-002", 14, "Damaged Marking", "Faded school crossing paint restored", "Jubilee Check Post Signal", "resolved"),
        ]
        for tno, rname, rcode, wnum, cat_lbl, title, landmark, st in comp_defs:
            road = roads[rcode]
            PublicComplaint.objects.get_or_create(
                tracking_number=tno,
                defaults={
                    "reporter_name": rname,
                    "reporter_email": f"{rname.split()[0].lower()}@example.com",
                    "road": road,
                    "ward": wards[wnum],
                    "category_label": cat_lbl,
                    "title": title,
                    "description": f"Citizen-reported road defect at {landmark}. Requesting municipal inspection.",
                    "landmark": landmark,
                    "latitude": road.start_latitude + 0.001,
                    "longitude": road.start_longitude + 0.001,
                    "status": st,
                    "public_response_note": "Work order completed and quality-checked." if st == "resolved" else "Queued with Ward Maintenance Desk.",
                    "feedback_rating": 5 if st == "resolved" else None,
                    "feedback_comment": "Prompt resurfacing, thank you." if st == "resolved" else "",
                },
            )

        # 11. AI Model Registry (with real CPU benchmark evaluation!)
        ds_baseline, _ = TrainingDataset.objects.get_or_create(
            name="RoadEye Synthetic Deterioration Baseline",
            defaults={
                "version": "1.0",
                "source_type": "synthetic_baseline",
                "image_count": 0,
                "annotation_count": 360,
                "is_synthetic_baseline": True,
                "description": "Reproducible local tabular baseline generated by ai_engine/prediction/predictive_models.py for CI & benchmarking.",
            },
        )
        m_cv, _ = AIModel.objects.get_or_create(
            name="RoadEye OpenCV CV Baseline",
            defaults={"task_type": "detection", "framework": "OpenCV 5", "description": "Zero-external-API adaptive morphological pothole, crack, waterlog, and edge detector."},
        )
        ModelVersion.objects.get_or_create(
            ai_model=m_cv,
            version_tag="1.0.0-cv-baseline",
            defaults={"status": "active", "hyperparameters": {"confidence_threshold": 0.30, "clahe_clip": 2.2}, "notes": "Active local default inference engine."},
        )
        m_yolo, _ = AIModel.objects.get_or_create(
            name="RoadEye YOLOv8 Adapter",
            defaults={"task_type": "detection", "framework": "PyTorch / Ultralytics", "description": "Drop-in object detection adapter. Requires locally trained RDD2022/custom .pt weights to activate."},
        )
        ModelVersion.objects.get_or_create(
            ai_model=m_yolo,
            version_tag="0.1.0-adapter-ready",
            defaults={"status": "draft", "notes": "Weights not bundled; attach trained .pt path via ROADEYE_YOLO_WEIGHTS_PATH."},
        )
        m_rf, _ = AIModel.objects.get_or_create(
            name="RoadEye Deterioration Forecaster",
            defaults={"task_type": "prediction", "framework": "Scikit-learn / XGBoost", "description": "Compares Random Forest vs XGBoost regressors on road age, traffic, monsoon exposure, and defect history."},
        )
        v_rf, created_v = ModelVersion.objects.get_or_create(
            ai_model=m_rf,
            version_tag="1.0.0-rf-xgb",
            defaults={"dataset": ds_baseline, "status": "active", "trained_by": users["analytics"], "notes": "Evaluated locally on synthetic baseline dataset."},
        )
        if created_v:
            comp = compare_deterioration_models()
            best_name = comp["recommended_model"]
            best = comp["models"][best_name]
            ModelEvaluation.objects.create(
                model_version=v_rf,
                dataset_label=f"{comp['data_source']} (n={comp['sample_count']})",
                is_baseline_benchmark=True,
                mae=best["mae"],
                rmse=best["rmse"],
                r2_score=best["r2"],
                confusion_matrix_json={
                    "recommended_model": best_name,
                    "random_forest": comp["models"]["random_forest"],
                    "xgboost": comp["models"].get("xgboost"),
                },
                notes="Computed live via scikit-learn/xgboost on synthetic_baseline features.",
            )

        # 12. Notifications & System Settings
        if not Notification.objects.exists():
            for recipient in [users["super_admin"], users["commissioner"], users["engineer"]]:
                Notification.objects.create(
                    recipient=recipient,
                    notification_type="critical_damage",
                    title="High-risk hotspot identified on Gachibowli ORR Link",
                    message="DBSCAN spatial analysis flagged repeated pothole and waterlogging clusters near RD-W25-004.",
                    link_url="/app/map",
                    severity="critical",
                )
                Notification.objects.create(
                    recipient=recipient,
                    notification_type="inspection_assigned",
                    title="Field inspection INS-2026-0101 in progress",
                    message="Ananya Kulkarni is currently auditing Gachibowli ORR Service Link.",
                    link_url="/app/inspections",
                    severity="info",
                )

        SystemSetting.objects.get_or_create(
            key="demo_mode_banner",
            defaults={"value_json": {"enabled": True, "label": "Demo Municipal Dataset"}, "category": "platform", "description": "Display clear demo/baseline data transparency badges."},
        )
        SystemSetting.objects.get_or_create(
            key="detection_defaults",
            defaults={"value_json": {"confidence_threshold": 0.30, "assumed_lane_width_m": 3.5}, "category": "ai_engine", "description": "Default local OpenCV baseline thresholds."},
        )

        self.stdout.write(self.style.SUCCESS("RoadEye seed complete! Demo credentials: admin@roadeye.gov.in / RoadEye@2026!"))
