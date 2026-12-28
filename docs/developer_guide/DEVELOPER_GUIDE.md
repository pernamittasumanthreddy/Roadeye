# RoadEye — Developer Guide

## Repository Structure
```text
roadeye/
├── ai_engine/        # Local OpenCV, Scikit-learn, XGBoost, PyTorch blueprints
├── backend/          # Django 6 + DRF + SimpleJWT + Celery (11 modular apps)
├── frontend/         # React 19 + Vite + TypeScript + Tailwind + Framer Motion + Leaflet
├── database/         # PostgreSQL/PostGIS initialization scripts
├── infrastructure/   # Dockerfiles & Nginx reverse proxy
├── docs/             # Architecture, ER diagrams, API, AI/ML, testing, manuals
└── tests/            # pytest AI + end-to-end backend API tests
```

## Local Setup
1. **Backend:** `cd backend && python manage.py migrate && python manage.py seed_roadeye && python manage.py runserver 8000`
2. **Frontend:** `cd frontend && npm install && npm run dev`
3. **Baseline ML Benchmark:** `python -m ai_engine.training.train_baselines`
4. **Lint & Tests:** `ruff check backend ai_engine`, `pytest -v`, `cd frontend && npm run typecheck && npm run test && npm run build`
