"""Reproducible CLI baseline training & benchmark script for RoadEye ML models.

Note: Runs fully locally on CPU with zero external downloads. When real labeled
municipal records are absent, clearly marks benchmark results as `synthetic_baseline`.
"""

from __future__ import annotations

import json
from pathlib import Path

from ai_engine.prediction.predictive_models import compare_deterioration_models


def main() -> None:
    report = compare_deterioration_models(df=None)
    out_path = Path("ai_engine/model_registry/baseline_evaluation.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Saved baseline evaluation report to {out_path}")


if __name__ == "__main__":
    main()
