# RoadEye — AI/ML Engine & Algorithms

## Zero-External-API Local Pipeline

1. **Preprocessing (`ai_engine/preprocessing/image_pipeline.py`)**
   - Bilateral denoising + LAB-space CLAHE luminance enhancement.
   - Image quality diagnostics: resolution, Laplacian blur variance, exposure, glare ratio.
   - 64-bit difference hash (`dHash`) for duplicate detection (Hamming distance <= 6).
   - Trapezoidal road-surface ROI mask suppressing sky/canopy noise.
   - OpenCV video frame extractor (`cv2.VideoCapture`).

2. **Detection (`ai_engine/detection/`)**
   - **OpenCV CV Baseline (`cv_detector.py`)**: Adaptive percentile local-contrast cavity detection (potholes), black-hat morphological crack network grouping (longitudinal, transverse, alligator), specular smoothness waterlogging cues, and center-relative border crumbling (edge damage).
   - **Modular YOLO Adapter (`yolo_adapter.py`)**: Loads local Ultralytics `.pt` weights via `ROADEYE_YOLO_WEIGHTS_PATH`. When absent, delegates cleanly to `RoadDefectCVDetector` and tags output as `opencv_cv_baseline`.

3. **Classification (`ai_engine/classification/cnn_classifier.py`)**
   - Handcrafted feature extraction (intensity quantiles, Sobel orientation histogram, Laplacian texture, HSV summary) + Scikit-learn `RandomForestClassifier`.
   - Documented `RoadDefectCNN-v1` PyTorch architecture blueprint.

4. **Segmentation (`ai_engine/segmentation/mask_segmenter.py`)**
   - Adaptive Gaussian thresholding + morphological contour polygon extraction.
   - Documented `RoadEye-UNet-Lite` PyTorch blueprint.

5. **Predictive Maintenance (`ai_engine/prediction/predictive_models.py`)**
   - **Random Forest vs XGBoost** regressor comparison on road age, traffic index, monsoon exposure, repair age, recent defect count, and surface type.
   - **DBSCAN Spatial Clustering** using haversine great-circle distance (`eps_km`).
   - **Damped-Trend + Monsoon Seasonal Forecast** producing 6-month repair demand bands.

6. **Evaluation (`ai_engine/evaluation/metrics.py`)**
   - Real IoU, AP@0.5 (`mAP50`), precision, recall, F1, confusion matrix, MAE, RMSE, and R².
