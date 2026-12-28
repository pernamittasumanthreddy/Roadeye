# RoadEye — Dataset Specification & RDD2022 Mapping

## Taxonomy (10 Configurable Defect Classes)
| ID | RoadEye Code | RDD2022 Equivalent |
|----|--------------|--------------------|
| 0 | `pothole` | `D40` |
| 1 | `longitudinal_crack` | `D00` |
| 2 | `transverse_crack` | `D10` |
| 3 | `alligator_crack` | `D20` |
| 4 | `surface_deterioration` | Custom |
| 5 | `edge_damage` | Custom |
| 6 | `uneven_surface` | Custom |
| 7 | `waterlogging` | Custom |
| 8 | `damaged_marking` | `D43`, `D44` |
| 9 | `other_defect` | Custom |

## Conversion & Validation Tools
- Convert XML annotations: `ai_engine/datasets/rdd2022_importer.py`
- Validate YOLO labels: `ai_engine/datasets/validator.py`
- Generate training YAML: `ai_engine/training/yolo_config.py`

## Synthetic Baseline Disclosure
Tabular risk-forecasting benchmarks shipped by default use `build_synthetic_deterioration_dataset()` and are strictly labeled `is_synthetic_baseline = True`.
