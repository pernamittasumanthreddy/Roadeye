"""Celery asynchronous task definitions for RoadEye background processing."""

from __future__ import annotations

import logging

from celery import shared_task

logger = logging.getLogger("roadeye.tasks")


@shared_task(bind=True, max_retries=2, default_retry_delay=15)
def recalculate_all_road_health_task(self) -> dict[str, int]:
    """Nightly/on-demand recalculation of Road Health Index across active corridors."""
    from apps.roads.models import Road
    from apps.roads.services import recalculate_road_health

    updated = 0
    for road in Road.objects.filter(is_deleted=False):
        recalculate_road_health(road, record_history=True)
        updated += 1
    logger.info("Recalculated health index for %d roads.", updated)
    return {"updated_roads": updated}


@shared_task(bind=True, max_retries=1)
def run_baseline_ml_benchmark_task(self, model_version_id: str) -> dict:
    """Run CPU Random Forest vs XGBoost benchmark asynchronously and persist evaluation."""
    from ai_engine.prediction.predictive_models import compare_deterioration_models
    from apps.model_registry.models import ModelEvaluation, ModelVersion

    version = ModelVersion.objects.get(id=model_version_id)
    report = compare_deterioration_models()
    rec = report["recommended_model"]
    best = report["models"][rec]
    ev = ModelEvaluation.objects.create(
        model_version=version,
        dataset_label=f"{report['data_source']} (n={report['sample_count']})",
        is_baseline_benchmark=report["data_source"] == "synthetic_baseline",
        mae=best["mae"],
        rmse=best["rmse"],
        r2_score=best["r2"],
        confusion_matrix_json=report,
        notes="Completed via Celery background worker.",
    )
    return {"evaluation_id": str(ev.id), "recommended_model": rec}
