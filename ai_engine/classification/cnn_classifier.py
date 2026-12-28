"""Road defect classification: local feature-based ML classifier + PyTorch CNN architecture."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score

from ai_engine.constants import DEFECT_CLASSES


def extract_patch_features(patch_bgr: np.ndarray) -> np.ndarray:
    """Extract compact deterministic texture, gradient, and color features from a defect crop."""
    resized = cv2.resize(patch_bgr, (64, 64), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(resized, cv2.COLOR_BGR2HSV)

    # Intensity stats
    mean_g, std_g = float(np.mean(gray)), float(np.std(gray))
    quantiles = np.quantile(gray, [0.1, 0.25, 0.5, 0.75, 0.9]).astype(np.float32)

    # Edge & gradient orientation stats (distinguishes longitudinal vs transverse cracks)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag, ang = cv2.cartToPolar(gx, gy, angleInDegrees=True)
    gx_mean = float(np.mean(np.abs(gx)))
    gy_mean = float(np.mean(np.abs(gy)))
    lap_var = float(cv2.Laplacian(gray, cv2.CV_32F).var())
    edge_density = float(np.mean(cv2.Canny(gray, 60, 150) > 0))
    orient_hist, _ = np.histogram(ang, bins=8, range=(0, 360), weights=mag, density=False)
    orient_hist = orient_hist / (np.sum(orient_hist) + 1e-6)

    # HSV summary for waterlogging / faded yellow-white road markings
    sat_mean, sat_std = float(np.mean(hsv[:, :, 1])), float(np.std(hsv[:, :, 1]))
    val_mean, val_std = float(np.mean(hsv[:, :, 2])), float(np.std(hsv[:, :, 2]))

    # Dark cavity ratio (pothole indicator)
    dark_ratio = float(np.mean(gray < (mean_g - 0.85 * std_g)))

    feats = np.concatenate(
        [
            np.array(
                [mean_g, std_g, gx_mean, gy_mean, lap_var, edge_density, sat_mean, sat_std, val_mean, val_std, dark_ratio],
                dtype=np.float32,
            ),
            quantiles,
            orient_hist.astype(np.float32),
        ]
    )
    return feats


class PatchFeatureClassifier:
    """Scikit-learn RandomForest classifier over handcrafted pavement defect features."""

    def __init__(self, model_path: str | Path | None = None) -> None:
        self.model_path = Path(model_path) if model_path else None
        self.clf: RandomForestClassifier | None = None
        self.classes: list[str] = list(DEFECT_CLASSES.keys())
        if self.model_path and self.model_path.exists():
            bundle = joblib.load(self.model_path)
            self.clf = bundle["model"]
            self.classes = bundle["classes"]

    def train(self, X: np.ndarray, y: list[str], save_path: str | Path | None = None) -> dict[str, Any]:
        self.clf = RandomForestClassifier(n_estimators=120, max_depth=14, random_state=42, n_jobs=-1)
        self.clf.fit(X, y)
        self.classes = list(self.clf.classes_)
        preds = self.clf.predict(X)
        metrics = {
            "train_accuracy": round(float(accuracy_score(y, preds)), 4),
            "train_macro_f1": round(float(f1_score(y, preds, average="macro")), 4),
            "classes": self.classes,
        }
        if save_path:
            p = Path(save_path)
            p.parent.mkdir(parents=True, exist_ok=True)
            joblib.dump({"model": self.clf, "classes": self.classes}, p)
        return metrics

    def predict_patch(self, patch_bgr: np.ndarray) -> tuple[str, float]:
        if self.clf is None:
            return "other_defect", 0.0
        feats = extract_patch_features(patch_bgr).reshape(1, -1)
        probs = self.clf.predict_proba(feats)[0]
        idx = int(np.argmax(probs))
        return str(self.classes[idx]), float(probs[idx])


def build_pytorch_cnn_spec(num_classes: int = 10) -> dict[str, Any]:
    """Return architecture blueprint and optional torch module factory for RoadDefectCNN."""
    spec: dict[str, Any] = {
        "architecture": "RoadDefectCNN-v1",
        "input_shape": [3, 224, 224],
        "num_classes": num_classes,
        "blocks": [
            "Conv2d(3, 32, 3, pad=1) + BN + ReLU + MaxPool2d(2)",
            "Conv2d(32, 64, 3, pad=1) + BN + ReLU + MaxPool2d(2)",
            "Conv2d(64, 128, 3, pad=1) + BN + ReLU + MaxPool2d(2)",
            "Conv2d(128, 256, 3, pad=1) + BN + ReLU + AdaptiveAvgPool2d(1)",
            f"Dropout(0.3) + Linear(256, {num_classes})",
        ],
        "torch_available": False,
    }
    try:
        import torch  # noqa: F401  # type: ignore[import-not-found]

        spec["torch_available"] = True
    except ImportError:
        spec["torch_available"] = False
    return spec
