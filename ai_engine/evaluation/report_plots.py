"""Headless Matplotlib exporter for confusion matrices in the RoadEye editorial palette."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap


def save_confusion_matrix_png(
    matrix: list[list[int]] | np.ndarray,
    labels: list[str],
    output_path: str | Path,
    title: str = "RoadEye Confusion Matrix",
) -> Path:
    """Render a forest-green/ivory/terracotta confusion matrix heatmap to PNG."""
    arr = np.asarray(matrix, dtype=np.float64)
    cmap = LinearSegmentedColormap.from_list("roadeye", ["#FAF8F2", "#A8B7A3", "#17392B", "#102B20"])

    fig, ax = plt.subplots(figsize=(max(5, len(labels) * 0.9), max(4, len(labels) * 0.8)))
    im = ax.imshow(arr, interpolation="nearest", cmap=cmap)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    ax.set(
        xticks=np.arange(len(labels)),
        yticks=np.arange(len(labels)),
        xticklabels=labels,
        yticklabels=labels,
        title=title,
        ylabel="True Label",
        xlabel="Predicted Label",
    )
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right", rotation_mode="anchor", fontsize=8)
    plt.setp(ax.get_yticklabels(), fontsize=8)

    thresh = arr.max() / 2.0 if arr.size else 0.0
    for i in range(arr.shape[0]):
        for j in range(arr.shape[1]):
            ax.text(
                j,
                i,
                f"{int(arr[i, j])}",
                ha="center",
                va="center",
                color="#F5F2E9" if arr[i, j] > thresh else "#102B20",
                fontsize=9,
                fontweight="bold",
            )

    fig.tight_layout()
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out
