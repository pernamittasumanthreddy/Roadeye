# RoadEye — UML Sequence Diagrams

## Detection & Field Verification Flow
```mermaid
sequenceDiagram
    participant U as Engineer / Inspector
    participant FE as React Detection Studio
    participant API as Django REST API
    participant CV as Local OpenCV Engine
    participant DB as Database

    U->>FE: Upload road photo + select corridor
    FE->>API: POST /api/v1/detection/analyze/
    API->>API: Verify extension & magic bytes
    API->>CV: analyze_image(bytes, conf)
    CV-->>API: Defects, polygons, enhanced & annotated JPG
    API->>DB: Save InspectionImage, DamageDetection, SeverityAssessment
    API-->>FE: DetectionJob JSON + notices
    U->>FE: Confirm or record field-verified area
    FE->>API: POST /api/v1/detection/detections/{id}/verify/
    API->>DB: Update verification_status & recalculate severity
```

## Public Citizen Complaint Flow
```mermaid
sequenceDiagram
    participant C as Citizen
    participant P as Public Portal
    participant API as Complaints API
    participant DB as Database

    C->>P: Submit defect photo & landmark
    P->>API: POST /api/v1/public/complaints/
    API->>DB: Fuzzy + geo duplicate lookup
    API->>DB: Create PublicComplaint (RDE-YYYY-NNNNNN)
    API-->>P: Tracking ID & duplicate notice
    C->>P: Track status / submit 1-5 rating
    P->>API: GET/POST /api/v1/public/complaints/track/{id}/
```
