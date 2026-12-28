# RoadEye — API Reference

Interactive OpenAPI/Swagger documentation is served live at `http://localhost:8000/api/docs/`.

## Authentication
- `POST /api/v1/auth/login/` — Obtain JWT access & refresh pair
- `POST /api/v1/auth/refresh/` — Rotate refresh token
- `POST /api/v1/auth/register/` — Register public citizen account
- `GET /api/v1/auth/me/` — Current authenticated user profile
- `POST /api/v1/auth/password-reset/` & `/confirm/` — Reset token workflow

## Core Modules
- `GET/POST /api/v1/roads/`, `GET /api/v1/roads/geojson/`
- `POST /api/v1/detection/analyze/` (multipart `images` or `video`)
- `GET /api/v1/detection/jobs/<id>/export_pdf/` & `/export_csv/`
- `POST /api/v1/detection/detections/<id>/verify/`
- `GET /api/v1/severity-assessments/`
- `GET/POST /api/v1/inspections/`, `POST /api/v1/inspections/<id>/advance_status/`
- `GET/POST /api/v1/work-orders/`, `POST /api/v1/work-orders/<id>/transition/`
- `POST /api/v1/public/complaints/`, `GET/POST /api/v1/public/complaints/track/<tracking_number>/`
- `GET /api/v1/analytics/overview/`, `/predictive/`, `/export/<pdf|csv|xlsx>/`
- `GET/POST /api/v1/ai-models/`, `/model-versions/<id>/activate/`, `/run_baseline_benchmark/`
- `GET /api/v1/notifications/`, `/unread_count/`, `POST /mark_all_read/`
- `GET /api/v1/health/`, `/audit/logs/`, `/settings/`
