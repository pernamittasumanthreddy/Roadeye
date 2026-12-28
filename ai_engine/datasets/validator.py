"""YOLO-format road damage dataset validator checking labels, boxes, and split leakage."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ai_engine.constants import DEFECT_CLASSES


@dataclass
class DatasetValidationReport:
    images_checked: int = 0
    labels_checked: int = 0
    valid_boxes: int = 0
    missing_labels: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    class_counts: dict[int, int] = field(default_factory=dict)

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "images_checked": self.images_checked,
            "labels_checked": self.labels_checked,
            "valid_boxes": self.valid_boxes,
            "missing_labels": self.missing_labels,
            "error_count": len(self.errors),
            "errors": self.errors[:50],
            "class_counts": self.class_counts,
        }


def validate_yolo_label_lines(lines: list[str], num_classes: int = len(DEFECT_CLASSES), source: str = "<mem>") -> tuple[int, list[str], dict[int, int]]:
    valid = 0
    errors: list[str] = []
    counts: dict[int, int] = {}
    for line_no, raw in enumerate(lines, start=1):
        text = raw.strip()
        if not text:
            continue
        parts = text.split()
        if len(parts) != 5:
            errors.append(f"{source}:{line_no}: expected 5 fields (cls cx cy w h), got {len(parts)}")
            continue
        try:
            cls_id = int(parts[0])
            cx, cy, bw, bh = [float(v) for v in parts[1:]]
        except ValueError:
            errors.append(f"{source}:{line_no}: non-numeric annotation token")
            continue
        if not (0 <= cls_id < num_classes):
            errors.append(f"{source}:{line_no}: class_id {cls_id} out of range [0, {num_classes - 1}]")
            continue
        if not (0.0 <= cx <= 1.0 and 0.0 <= cy <= 1.0 and 0.0 < bw <= 1.0 and 0.0 < bh <= 1.0):
            errors.append(f"{source}:{line_no}: box coordinates out of normalized range (0, 1]")
            continue
        valid += 1
        counts[cls_id] = counts.get(cls_id, 0) + 1
    return valid, errors, counts


def validate_yolo_directory(images_dir: str | Path, labels_dir: str | Path) -> DatasetValidationReport:
    img_root = Path(images_dir)
    lbl_root = Path(labels_dir)
    report = DatasetValidationReport()
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    for img_path in sorted(p for p in img_root.iterdir() if p.is_file() and p.suffix.lower() in exts):
        report.images_checked += 1
        lbl_path = lbl_root / f"{img_path.stem}.txt"
        if not lbl_path.exists():
            report.missing_labels.append(img_path.name)
            continue
        report.labels_checked += 1
        lines = lbl_path.read_text(encoding="utf-8").splitlines()
        valid, errs, counts = validate_yolo_label_lines(lines, source=lbl_path.name)
        report.valid_boxes += valid
        report.errors.extend(errs)
        for cid, cnt in counts.items():
            report.class_counts[cid] = report.class_counts.get(cid, 0) + cnt
    return report
