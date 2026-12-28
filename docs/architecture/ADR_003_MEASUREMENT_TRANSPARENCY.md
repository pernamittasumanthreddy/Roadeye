# ADR-003: Strict Separation of Image-Estimated vs Field-Verified Measurements

- **Status:** Accepted
- **Date:** 2026-12-28

## Context
Monocular smartphone or dashcam images lack physical depth/scale calibration unless paired with known reference targets or lidar. Presenting raw pixel estimates as billed quantities creates financial and safety risk.

## Decision
Persist `measurement_source` (`image_estimated` | `field_verified`) on `DamageDetection` and `is_field_verified` + `verified_area_sqm` on `SeverityAssessment`.

## Consequences
- Every UI table, detection overlay, PDF report, and API payload surfaces measurement provenance explicitly.
- Severity scores recalculate automatically once an inspector submits verified field measurements.
