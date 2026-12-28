# ADR-001: Local-First Computer Vision Inference

- **Status:** Accepted
- **Date:** 2026-12-28

## Context
RoadEye targets Indian municipal deployments that often operate under restricted internet connectivity and tight operational budgets without recurring per-image cloud AI fees.

## Decision
Run image preprocessing, enhancement, defect detection, segmentation, clustering, and forecasting locally via OpenCV, NumPy, Scikit-learn, and XGBoost. Provide a pluggable `YOLODetectorAdapter` for locally trained `.pt` weights.

## Consequences
- Zero external AI API dependencies or recurring token costs.
- When trained weights are absent, outputs explicitly tag `engine_mode = "opencv_cv_baseline"`.
