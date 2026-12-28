# RoadEye

**Intelligent Road Damage Detection, Analysis & Infrastructure Management Platform**

RoadEye is a full-stack, enterprise-oriented municipal road monitoring platform designed for Indian urban and arterial infrastructure workflows. It integrates local computer vision (OpenCV + modular PyTorch/YOLO adapters), machine learning risk forecasting (Random Forest, XGBoost, DBSCAN, seasonal time-series), transparent severity and repair priority scoring, geographic road intelligence (Leaflet + local GeoJSON), field inspection workflows, maintenance work-order execution, public citizen reporting, and audit-ready analytics.

> **Transparency Notice:** RoadEye performs real local OpenCV-based defect analysis out of the box and supports loading trained Ultralytics/PyTorch YOLO weights (`ai_engine/model_registry/`). When trained deep-learning weights are not installed, detection outputs explicitly label themselves as **`opencv_cv_baseline`** (computer vision baseline) and never present unverified or fabricated metrics as production deep-learning accuracy. Image-based dimensions are strictly marked as **estimated**, distinct from **field-verified** measurements.

---

## Core Modules

| # | Module | Description |
|---|--------|-------------|
| 01 | **Authentication & Identity** | JWT auth, RBAC across 8 municipal roles, sessions, login history, password reset |
| 02 | **Intelligent Damage Detection** | Multi-image & video upload, frame extraction, CLAHE preprocessing, bounding boxes, segmentation overlays, duplicate check |
| 03 | **Damage Severity Assessment** | Transparent Critical/High/Medium/Low scoring separating estimated vs field-verified dimensions |
| 04 | **Road Asset Registry** | Roads, segments, surface metadata, wards, departments, condition history |
| 05 | **Geographic Road Intelligence** | Interactive Leaflet map with local GeoJSON layers, severity markers, DBSCAN clusters, offline-friendly fallback |
| 06 | **Field Inspection Management** | Mobile-ready inspector assignments, evidence uploads, AI verification workflow |
| 07 | **Maintenance & Repair** | Work orders, contractor assignment, cost/material estimates, before/after verification |
| 08 | **Priority Management** | Explainable multi-factor repair priority scoring with critical infrastructure proximity |
| 09 | **Public Complaint Portal** | Secure citizen reporting, tracking IDs (`RDE-YYYY-NNNNNN`), duplicate detection, post-repair feedback |
| 10 | **Predictive Maintenance** | Random Forest vs XGBoost risk forecasting, DBSCAN spatial hotspots, demand forecasting |
| 11 | **Analytics & Reporting Studio** | Live DB-backed charts, date/ward/severity filters, PDF / CSV / Excel exports |
| 12 | **AI Model Management Studio** | Model registry, version tracking, confusion matrix, P/R/F1/mAP comparisons, activation/rollback |
| 13 | **Notifications & Alerts** | In-app alerts for critical damage, inspections, work orders, and complaints |
| 14 | **Audit & System Administration** | Activity trails, change history, health checks, backups metadata, settings |

---

## Technology Stack

- **Frontend:** React 19, Vite, TypeScript, Tailwind CSS, Framer Motion, React Router, TanStack Query, Recharts, Leaflet, Lucide React, React Hook Form, Zod
- **Backend:** Python 3.12, Django 6, Django REST Framework, SimpleJWT, drf-spectacular (OpenAPI), Celery, Redis, WebSockets-ready ASGI
- **Database:** PostgreSQL + PostGIS (production / Docker), SQLite (zero-config local development)
- **AI / ML Engine:** OpenCV, NumPy, Pandas, Scikit-learn, XGBoost, SciPy, Pillow, modular PyTorch/YOLO & CNN/U-Net templates
- **DevOps:** Docker, Docker Compose, Nginx, GitHub Actions CI, pytest, Vitest, Ruff

---

## Quick Start (Local Development)

### 1. Backend
```bash
cd backend
python manage.py migrate
python manage.py seed_roadeye
python manage.py runserver 8000
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. API documentation is available at `http://localhost:8000/api/docs/`.

### Demo Accounts (Seeded Local Mode)
| Role | Email | Password |
|------|-------|----------|
| Super Administrator | `admin@roadeye.gov.in` | `RoadEye@2026!` |
| Municipal Commissioner | `commissioner@roadeye.gov.in` | `RoadEye@2026!` |
| Road Engineer | `engineer@roadeye.gov.in` | `RoadEye@2026!` |
| Field Inspector | `inspector@roadeye.gov.in` | `RoadEye@2026!` |
| Maintenance Supervisor | `supervisor@roadeye.gov.in` | `RoadEye@2026!` |
| Contractor | `contractor@roadeye.gov.in` | `RoadEye@2026!` |
| Analytics Officer | `analytics@roadeye.gov.in` | `RoadEye@2026!` |
| Citizen | `citizen@roadeye.gov.in` | `RoadEye@2026!` |

---

## Docker Deployment
```bash
cp .env.example .env
docker compose up --build
```

---

## Documentation
- [Architecture Overview](docs/architecture/ARCHITECTURE.md)
- [Database Schema & ER Diagram](docs/database/DATABASE_SCHEMA.md)
- [AI/ML Pipeline & Algorithms](docs/modules/AI_ML_ENGINE.md)
- [API Reference](docs/api/API_REFERENCE.md)
- [Testing Guide](docs/testing/TESTING_GUIDE.md)
- [User Manual](docs/user_manual/USER_MANUAL.md)
- [Developer Guide](docs/developer_guide/DEVELOPER_GUIDE.md)

## License
MIT License — see [LICENSE](LICENSE).
