# RoadEye — Data Flow Diagrams (Mermaid)

## Level-0 Context DFD
```mermaid
flowchart LR
    Citizen[Public Citizen] -->|Submit Complaint / Track ID| RE((RoadEye Platform))
    Inspector[Field Inspector] -->|Photos / Videos / Field Checklists| RE
    Engineer[Road Engineer] -->|Verification / Approvals| RE
    Contractor[Maintenance Contractor] -->|Repair Status / Proof| RE
    RE -->|PDF/CSV/Excel Reports & Alerts| Commissioner[Municipal Commissioner]
```

## Level-1 Core Pipeline DFD
```mermaid
flowchart TD
    Upload[Image / Video Upload] --> Validate[Extension & Magic-Byte Check]
    Validate --> Preprocess[CLAHE + Quality + dHash]
    Preprocess --> Detect[OpenCV Baseline / YOLO Adapter]
    Detect --> Score[Severity Assessment Engine]
    Score --> DB[(RoadEye Database)]
    DB --> Priority[Priority Scoring Engine]
    Priority --> WO[Repair Work Orders]
    DB --> Analytics[Analytics & Predictive Forecasting]
```
