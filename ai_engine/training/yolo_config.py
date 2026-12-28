"""Reproducible YAML dataset and training config builder for local YOLO fine-tuning."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from ai_engine.constants import DEFECT_CLASSES


def build_yolo_dataset_yaml(dataset_root: str | Path) -> dict[str, Any]:
    names = {idx: code for idx, code in enumerate(DEFECT_CLASSES.keys())}
    return {
        "path": str(dataset_root),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "nc": len(names),
        "names": names,
    }


def build_training_hyperparams(
    epochs: int = 80,
    imgsz: int = 640,
    batch: int = 16,
    lr0: float = 0.003,
    model_arch: str = "yolov8s.pt",
) -> dict[str, Any]:
    return {
        "model": model_arch,
        "epochs": max(1, epochs),
        "imgsz": imgsz,
        "batch": max(1, batch),
        "optimizer": "AdamW",
        "lr0": lr0,
        "cos_lr": True,
        "patience": 18,
        "mosaic": 0.6,
        "fliplr": 0.5,
        "hsv_v": 0.25,
        "project": "ai_engine/model_registry/runs",
        "name": "roadeye_local_yolo",
    }


def write_training_configs(dataset_root: str | Path, output_dir: str | Path) -> tuple[Path, Path]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    data_file = out / "roadeye_data.yaml"
    train_file = out / "roadeye_train_config.yaml"
    data_file.write_text(yaml.safe_dump(build_yolo_dataset_yaml(dataset_root), sort_keys=False), encoding="utf-8")
    train_file.write_text(yaml.safe_dump(build_training_hyperparams(), sort_keys=False), encoding="utf-8")
    return data_file, train_file
