# RoadEye — Database Schema & ER Diagram

All tables use UUID primary keys, `created_at` / `updated_at` timestamps, and soft deletion on core road assets. PostgreSQL + PostGIS runs in Docker/production; SQLite runs out of the box locally.

```mermaid
erDiagram
    MUNICIPALITY ||--o{ WARD : contains
    MUNICIPALITY ||--o{ DEPARTMENT : owns
    ROLE ||--o{ USER : assigns
    WARD ||--o{ ROAD : governs
    ROAD ||--o{ ROAD_SEGMENT : splits_into
    ROAD ||--o{ ROAD_CONDITION_HISTORY : tracks
    ROAD ||--o{ INSPECTION : audited_by
    ROAD ||--o{ PUBLIC_COMPLAINT : receives
    ROAD ||--o{ WORK_ORDER : maintains
    DETECTION_JOB ||--o{ INSPECTION_IMAGE : processes
    INSPECTION_IMAGE ||--o{ DAMAGE_DETECTION : detects
    DAMAGE_CATEGORY ||--o{ DAMAGE_DETECTION : classifies
    DAMAGE_DETECTION ||--|| SEVERITY_ASSESSMENT : scored_by
    CONTRACTOR ||--o{ WORK_ORDER : executes
    WORK_ORDER ||--o{ REPAIR_ACTIVITY : logs
    WORK_ORDER ||--o{ REPAIR_EVIDENCE : verifies
    AI_MODEL ||--o{ MODEL_VERSION : versions
    MODEL_VERSION ||--o{ MODEL_EVALUATION : evaluates
```

## Key Transparency Fields
- `DamageDetection.measurement_source`: strictly distinguishes `image_estimated` vs `field_verified`.
- `SeverityAssessment.is_field_verified`: boolean locking whether an inspector verified physical area & depth.
- `TrainingDataset.is_synthetic_baseline`: boolean labeling reproducible baseline benchmarks honestly.
