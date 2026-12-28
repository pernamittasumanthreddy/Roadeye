"""Batch folder inference runner producing JSON & CSV inspection manifests."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

from ai_engine.inference.service import RoadEyeInferenceService
from ai_engine.preprocessing.image_pipeline import hamming_distance_hex

SUPPORTED_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def run_batch_folder(
    input_dir: str | Path,
    output_dir: str | Path,
    confidence_threshold: float = 0.30,
    weights_path: str | None = None,
) -> dict[str, Any]:
    """Scan a directory of road images, run local inference, flag duplicates, and write reports."""
    in_path = Path(input_dir)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    annotated_dir = out_path / "annotated"
    annotated_dir.mkdir(exist_ok=True)

    service = RoadEyeInferenceService(weights_path=weights_path, confidence_threshold=confidence_threshold)
    images = sorted(p for p in in_path.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)

    seen_hashes: list[tuple[str, str]] = []
    items: list[dict[str, Any]] = []
    csv_rows: list[list[Any]] = []
    total_defects = 0

    for img_file in images:
        result, _, annotated_jpg = service.analyze_image(img_file, confidence_threshold=confidence_threshold)
        ann_path = annotated_dir / f"ann_{img_file.stem}.jpg"
        ann_path.write_bytes(annotated_jpg)

        duplicate_of = next(
            (name for name, h in seen_hashes if hamming_distance_hex(result.perceptual_hash, h) <= 6),
            None,
        )
        seen_hashes.append((img_file.name, result.perceptual_hash))
        total_defects += result.total_count

        items.append(
            {
                "filename": img_file.name,
                "engine_mode": result.engine_mode,
                "perceptual_hash": result.perceptual_hash,
                "duplicate_of": duplicate_of,
                "defect_count": result.total_count,
                "class_counts": result.class_counts,
                "quality_score": round(result.quality.quality_score, 2),
                "annotated_output": str(ann_path),
            }
        )
        for d in result.defects:
            csv_rows.append(
                [
                    img_file.name,
                    result.engine_mode,
                    d.defect_class,
                    round(d.confidence, 4),
                    round(d.estimated_area_sqm, 3),
                    d.measurement_source,
                    duplicate_of or "",
                ]
            )

    summary = {
        "input_dir": str(in_path),
        "images_processed": len(images),
        "total_defects": total_defects,
        "engine_metadata": service.metadata(),
        "items": items,
    }
    (out_path / "manifest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with (out_path / "detections.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["filename", "engine_mode", "defect_class", "confidence", "est_area_sqm", "measurement_source", "duplicate_of"])
        writer.writerows(csv_rows)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RoadEye batch road image inference")
    parser.add_argument("input_dir", help="Directory containing road inspection images")
    parser.add_argument("output_dir", help="Directory where annotated images and manifests are saved")
    parser.add_argument("--conf", type=float, default=0.30, help="Minimum confidence threshold")
    parser.add_argument("--weights", default=None, help="Optional local YOLO .pt weights path")
    args = parser.parse_args()
    res = run_batch_folder(args.input_dir, args.output_dir, args.conf, args.weights)
    print(f"Processed {res['images_processed']} image(s), detected {res['total_defects']} defect(s).")


if __name__ == "__main__":
    main()
