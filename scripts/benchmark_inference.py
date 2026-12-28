"""Measure local OpenCV inference latency on bundled sample road photographs."""

from __future__ import annotations

import json
import time
from pathlib import Path

from ai_engine.inference.service import RoadEyeInferenceService


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    samples = sorted((root / "frontend" / "public" / "images").glob("*.jpg"))
    svc = RoadEyeInferenceService(confidence_threshold=0.30)
    results = []
    for path in samples:
        t0 = time.perf_counter()
        out, _, _ = svc.analyze_image(path)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        results.append(
            {
                "image": path.name,
                "resolution": f"{out.image_width}x{out.image_height}",
                "defects": out.total_count,
                "latency_ms": round(elapsed_ms, 1),
            }
        )
    print(json.dumps({"engine": svc.metadata()["engine_mode"], "benchmarks": results}, indent=2))


if __name__ == "__main__":
    main()
