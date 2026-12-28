"""Schema metadata and sanity checks for handcrafted patch classification features."""

from __future__ import annotations

import numpy as np

PATCH_FEATURE_NAMES: tuple[str, ...] = (
    "gray_mean",
    "gray_std",
    "sobel_x_abs_mean",
    "sobel_y_abs_mean",
    "laplacian_var",
    "canny_edge_density",
    "hsv_sat_mean",
    "hsv_sat_std",
    "hsv_val_mean",
    "hsv_val_std",
    "dark_cavity_ratio",
    "q10",
    "q25",
    "q50",
    "q75",
    "q90",
    "ori_bin_0",
    "ori_bin_1",
    "ori_bin_2",
    "ori_bin_3",
    "ori_bin_4",
    "ori_bin_5",
    "ori_bin_6",
    "ori_bin_7",
)


def validate_feature_vector(vec: np.ndarray) -> dict[str, bool | int]:
    arr = np.asarray(vec, dtype=np.float32)
    return {
        "expected_dim": len(PATCH_FEATURE_NAMES),
        "actual_dim": int(arr.size),
        "has_nan_or_inf": bool(not np.all(np.isfinite(arr))),
        "valid": bool(arr.size == len(PATCH_FEATURE_NAMES) and np.all(np.isfinite(arr))),
    }
