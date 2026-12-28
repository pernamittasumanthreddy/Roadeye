"""RoadEye AI/ML Engine package.

Provides local, zero-external-API computer vision preprocessing, defect detection
(real OpenCV baseline + optional PyTorch/YOLO weight adapter), segmentation,
feature-based classification, spatial clustering (DBSCAN), deterioration risk
forecasting (Random Forest & XGBoost), and evaluation metrics.
"""

__all__ = [
    "constants",
    "preprocessing",
    "detection",
    "classification",
    "segmentation",
    "prediction",
    "evaluation",
    "inference",
]
