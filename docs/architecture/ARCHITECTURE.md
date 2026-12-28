# RoadEye — Software Architecture

## System Overview

RoadEye uses a modular 4-tier architecture engineered for local-first AI inference and Indian municipal infrastructure workflows.

```mermaid
flowchart LR
    U[Browser / Mobile Field Inspector] --> N[Nginx / Vite Dev Proxy]
    N --> FE[React 19 + TypeScript + Tailwind + Leaflet]
    N --> API[Django 6 + DRF + SimpleJWT API]
    API --> DB[(PostgreSQL + PostGIS / SQLite Dev)]
    API --> AI[Local AI/ML Engine: OpenCV + Sklearn + XGBoost + YOLO Adapter]
    API --> Q[Celery + Redis Task Queue]
    Q --> AI
    API --> MEDIA[(Local Media Storage: Original / Enhanced / Annotated)]
```

## Module Map (14 Functional Areas)
1. **Authentication & Identity (`apps/accounts`)**: JWT login/refresh/logout, registration, reset token flow, RBAC across 8 roles, login activity.
2. **Road Damage Detection (`apps/detection`)**: Image/batch/video uploads, CLAHE enhancement, perceptual hash deduplication, bounding boxes, PDF/CSV exports.
3. **Severity Assessment (`apps/severity`)**: Multi-factor score (0–100) clearly distinguishing `image_estimated` vs `field_verified` areas.
4. **Road Asset Registry (`apps/roads`)**: Roads, segments, surface metadata, condition history, GeoJSON export.
5. **Geographic Intelligence (`/app/map`)**: Leaflet + local GeoJSON corridors, severity markers, DBSCAN hotspots, offline base toggle.
6. **Field Inspection (`apps/inspections`)**: Inspector assignments, weather & surface notes, lifecycle advancement.
7. **Maintenance & Repairs (`apps/maintenance`)**: Contractors, work orders, materials, before/after evidence.
8. **Priority Engine (`apps/maintenance`)**: Explainable 0–100 score combining severity, traffic, critical infrastructure, complaints, recurrence, delay.
9. **Public Complaint Portal (`apps/complaints`)**: Zero-leak citizen form, tracking number (`RDE-YYYY-NNNNNN`), fuzzy/geo duplicate detection, post-repair ratings.
10. **Predictive Maintenance (`apps/analytics` + `ai_engine/prediction`)**: RF vs XGBoost baseline, DBSCAN hotspots, seasonal demand forecast.
11. **Analytics & Reporting (`apps/analytics`)**: Live DB charts, ward/severity filters, PDF/CSV/Excel exports.
12. **AI Model Registry (`apps/model_registry`)**: Models, versions, datasets, real benchmark triggers, activation/rollback.
13. **Notifications (`apps/notifications`)**: In-app alerts for critical damage, inspections, work orders.
14. **Audit & Admin (`apps/audit`)**: Mutating request audit middleware, error logs, system settings, health check.
