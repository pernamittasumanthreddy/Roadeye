# RoadEye — Testing Guide

## Backend & AI Engine (pytest)
```bash
pytest -v
```
Covers:
- Image quality diagnostics, CLAHE enhancement, perceptual `dHash` deduplication
- OpenCV baseline detection inference on road frames
- Random Forest / XGBoost benchmark, DBSCAN haversine clustering, demand forecasting
- IoU, AP@0.5, precision/recall/F1, confusion matrix evaluation
- JWT authentication & protected endpoint enforcement
- Image-estimated vs field-verified severity scoring
- Detection API upload + PDF/CSV report export
- Public complaint duplicate detection & non-leaking tracking response
- Work-order priority scoring & lifecycle transitions
- Live analytics & PDF/CSV/Excel exports

## Frontend (Vitest + TypeScript)
```bash
cd frontend
npm run typecheck
npm run test
npm run build
```
