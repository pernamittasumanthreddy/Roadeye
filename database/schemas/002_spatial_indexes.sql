-- RoadEye spatial & query performance indexes for PostgreSQL / PostGIS deployments.

CREATE INDEX IF NOT EXISTS idx_roads_ward_health ON roads_road (ward_id, health_index) WHERE is_deleted = false;
CREATE INDEX IF NOT EXISTS idx_roads_coords ON roads_road (start_latitude, start_longitude);
CREATE INDEX IF NOT EXISTS idx_detections_coords ON detection_damagedetection (latitude, longitude) WHERE latitude IS NOT NULL AND longitude IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_detections_code_created ON detection_damagedetection (defect_code, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_severity_level_score ON severity_severityassessment (level, score DESC);
CREATE INDEX IF NOT EXISTS idx_workorders_status_priority ON maintenance_workorder (status, priority_score DESC);
CREATE INDEX IF NOT EXISTS idx_complaints_status_ward ON complaints_publiccomplaint (status, ward_id);
CREATE INDEX IF NOT EXISTS idx_audit_resource_created ON audit_auditlog (resource_type, created_at DESC);
