"""Predictive road maintenance models: Random Forest, XGBoost, DBSCAN, and forecasting."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

try:
    from xgboost import XGBRegressor

    XGBOOST_AVAILABLE = True
except ImportError:  # pragma: no cover
    XGBRegressor = None  # type: ignore[assignment]
    XGBOOST_AVAILABLE = False

EARTH_RADIUS_KM = 6371.0


def build_synthetic_deterioration_dataset(n_samples: int = 360, seed: int = 42) -> pd.DataFrame:
    """Create a clearly-labeled synthetic baseline dataset for model benchmarking & CI."""
    rng = np.random.default_rng(seed)
    road_age = rng.uniform(1, 22, size=n_samples)
    traffic_index = rng.uniform(0.2, 1.0, size=n_samples)
    monsoon_exposure = rng.uniform(0.1, 1.0, size=n_samples)
    months_since_repair = rng.uniform(1, 60, size=n_samples)
    recent_defects = rng.poisson(3.2, size=n_samples)
    surface_quality_code = rng.integers(0, 3, size=n_samples)  # 0=concrete, 1=bitumen, 2=wbm

    risk = (
        12.0
        + 1.85 * road_age
        + 26.0 * traffic_index
        + 18.0 * monsoon_exposure
        + 0.42 * months_since_repair
        + 2.4 * recent_defects
        + 4.8 * surface_quality_code
        + rng.normal(0, 4.5, size=n_samples)
    )
    risk = np.clip(risk, 5.0, 99.0)

    return pd.DataFrame(
        {
            "road_age_years": np.round(road_age, 2),
            "traffic_index": np.round(traffic_index, 3),
            "monsoon_exposure": np.round(monsoon_exposure, 3),
            "months_since_repair": np.round(months_since_repair, 1),
            "recent_defects_count": recent_defects,
            "surface_type_code": surface_quality_code,
            "deterioration_risk_score": np.round(risk, 2),
        }
    )


FEATURE_COLS = [
    "road_age_years",
    "traffic_index",
    "monsoon_exposure",
    "months_since_repair",
    "recent_defects_count",
    "surface_type_code",
]


def compare_deterioration_models(df: pd.DataFrame | None = None) -> dict[str, Any]:
    """Train and compare Random Forest vs XGBoost regressors on historical/baseline road features."""
    data_source = "provided_records"
    if df is None or len(df) < 30:
        df = build_synthetic_deterioration_dataset()
        data_source = "synthetic_baseline"

    X = df[FEATURE_COLS].to_numpy(dtype=np.float32)
    y = df["deterioration_risk_score"].to_numpy(dtype=np.float32)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.22, random_state=42)

    results: dict[str, Any] = {
        "data_source": data_source,
        "sample_count": int(len(df)),
        "feature_columns": FEATURE_COLS,
        "models": {},
    }

    rf = RandomForestRegressor(n_estimators=140, max_depth=10, random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    rf_pred = rf.predict(X_test)
    results["models"]["random_forest"] = {
        "mae": round(float(mean_absolute_error(y_test, rf_pred)), 3),
        "rmse": round(float(np.sqrt(mean_squared_error(y_test, rf_pred))), 3),
        "r2": round(float(r2_score(y_test, rf_pred)), 4),
        "feature_importances": {
            col: round(float(imp), 4) for col, imp in zip(FEATURE_COLS, rf.feature_importances_)
        },
    }

    if XGBOOST_AVAILABLE and XGBRegressor is not None:
        xgb = XGBRegressor(
            n_estimators=140,
            max_depth=4,
            learning_rate=0.07,
            subsample=0.85,
            colsample_bytree=0.85,
            random_state=42,
            verbosity=0,
        )
        xgb.fit(X_train, y_train)
        xgb_pred = xgb.predict(X_test)
        results["models"]["xgboost"] = {
            "mae": round(float(mean_absolute_error(y_test, xgb_pred)), 3),
            "rmse": round(float(np.sqrt(mean_squared_error(y_test, xgb_pred))), 3),
            "r2": round(float(r2_score(y_test, xgb_pred)), 4),
            "feature_importances": {
                col: round(float(imp), 4) for col, imp in zip(FEATURE_COLS, xgb.feature_importances_)
            },
        }
        best = "xgboost" if results["models"]["xgboost"]["rmse"] < results["models"]["random_forest"]["rmse"] else "random_forest"
    else:
        best = "random_forest"

    results["recommended_model"] = best
    return results


def cluster_damage_hotspots(
    points: list[dict[str, Any]],
    eps_km: float = 0.65,
    min_samples: int = 3,
) -> list[dict[str, Any]]:
    """Cluster geocoded road defects using DBSCAN with haversine distance."""
    valid = [p for p in points if p.get("latitude") is not None and p.get("longitude") is not None]
    if len(valid) < min_samples:
        return []

    coords_rad = np.radians([[float(p["latitude"]), float(p["longitude"])] for p in valid])
    clustering = DBSCAN(eps=eps_km / EARTH_RADIUS_KM, min_samples=min_samples, metric="haversine").fit(coords_rad)
    labels = clustering.labels_

    clusters: dict[int, list[dict[str, Any]]] = {}
    for lbl, item in zip(labels, valid):
        if lbl == -1:
            continue
        clusters.setdefault(int(lbl), []).append(item)

    output: list[dict[str, Any]] = []
    for cid, items in sorted(clusters.items(), key=lambda kv: len(kv[1]), reverse=True):
        avg_lat = float(np.mean([float(x["latitude"]) for x in items]))
        avg_lng = float(np.mean([float(x["longitude"]) for x in items]))
        avg_sev = float(np.mean([float(x.get("severity_score", 50.0)) for x in items]))
        critical_count = sum(1 for x in items if x.get("severity_level") == "critical")
        output.append(
            {
                "cluster_id": f"HS-{cid + 1:02d}",
                "center_lat": round(avg_lat, 6),
                "center_lng": round(avg_lng, 6),
                "damage_count": len(items),
                "critical_count": critical_count,
                "avg_severity_score": round(avg_sev, 1),
                "risk_tier": "critical" if avg_sev >= 72 or critical_count >= 2 else "high" if avg_sev >= 52 else "medium",
            }
        )
    return output


def forecast_repair_demand(
    monthly_counts: list[dict[str, Any]],
    horizon_months: int = 6,
) -> list[dict[str, Any]]:
    """Produce a transparent damped-trend + seasonal-index demand forecast baseline."""
    if not monthly_counts:
        return []
    y = np.array([float(m.get("count", 0)) for m in monthly_counts], dtype=np.float64)
    labels = [str(m.get("month", f"M{i+1}")) for i, m in enumerate(monthly_counts)]
    n = len(y)
    if n < 2:
        last = float(y[-1])
        return [{"month": f"F+{i+1}", "predicted": round(last, 1), "lower": round(max(0, last * 0.8), 1), "upper": round(last * 1.2, 1)} for i in range(horizon_months)]

    x = np.arange(n, dtype=np.float64)
    slope, intercept = np.polyfit(x, y, deg=1)
    residuals = y - (intercept + slope * x)
    sigma = float(np.std(residuals)) if n > 2 else max(1.5, float(np.mean(y)) * 0.15)

    # Parse last YYYY-MM label if available
    last_label = labels[-1]
    year, month = 2026, 12
    if "-" in last_label:
        parts = last_label.split("-")
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            year, month = int(parts[0]), int(parts[1])

    forecasts: list[dict[str, Any]] = []
    # Slight Indian monsoon uplift hint (June-September) as domain prior
    monsoon_factor = {6: 1.18, 7: 1.26, 8: 1.24, 9: 1.15}
    for h in range(1, horizon_months + 1):
        nm = month + h
        ny = year + (nm - 1) // 12
        nm_mod = ((nm - 1) % 12) + 1
        damped_step = h * (0.92 ** (h - 1))
        base = max(0.0, intercept + slope * (n - 1 + damped_step))
        pred = base * monsoon_factor.get(nm_mod, 1.0)
        band = 1.28 * sigma * np.sqrt(1 + h / max(n, 3))
        forecasts.append(
            {
                "month": f"{ny:04d}-{nm_mod:02d}",
                "predicted": round(pred, 1),
                "lower": round(max(0.0, pred - band), 1),
                "upper": round(pred + band, 1),
                "seasonal_adjustment": monsoon_factor.get(nm_mod, 1.0),
            }
        )
    return forecasts
