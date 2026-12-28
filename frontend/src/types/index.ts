export type RoleCode =
  | "super_admin"
  | "commissioner"
  | "engineer"
  | "inspector"
  | "supervisor"
  | "contractor"
  | "analytics"
  | "citizen";

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  phone: string;
  employee_id: string;
  avatar_initials: string;
  role: string | null;
  role_code: RoleCode;
  role_name: string;
  department: string | null;
  department_name: string;
  municipality: string | null;
  municipality_name: string;
  is_active: boolean;
  last_login: string | null;
  created_at: string;
}

export interface Ward {
  id: string;
  ward_number: number;
  name: string;
  zone: string;
  center_latitude: number;
  center_longitude: number;
  population_estimate: number;
}

export interface Road {
  id: string;
  road_code: string;
  name: string;
  category: string;
  surface_type: string;
  municipality: string;
  ward: string;
  ward_name: string;
  ward_number: number;
  department_name: string;
  locality: string;
  length_km: number;
  width_meters: number;
  lanes: number;
  construction_year: number;
  last_maintenance_date: string | null;
  daily_traffic_estimate: number;
  near_critical_infra: boolean;
  critical_infra_note: string;
  health_index: number;
  monsoon_exposure: number;
  start_latitude: number;
  start_longitude: number;
  end_latitude: number;
  end_longitude: number;
  segment_count: number;
  damage_count: number;
}

export interface SeverityInfo {
  id: string;
  score: number;
  level: "critical" | "high" | "medium" | "low";
  area_component: number;
  type_component: number;
  confidence_component: number;
  road_importance_component: number;
  history_component: number;
  is_field_verified: boolean;
  verified_area_sqm: number | null;
  verified_depth_cm: number | null;
  explanation: string;
}

export interface DamageDetection {
  id: string;
  image: string;
  road: string | null;
  road_code: string;
  road_name: string;
  ward_name: string;
  category: string;
  category_name: string;
  category_color: string;
  defect_code: string;
  confidence: number;
  bbox_x: number;
  bbox_y: number;
  bbox_w: number;
  bbox_h: number;
  area_ratio: number;
  estimated_area_sqm: number;
  estimated_length_m: number;
  estimated_width_m: number;
  measurement_source: "image_estimated" | "field_verified";
  polygon_norm: number[][];
  latitude: number | null;
  longitude: number | null;
  verification_status: "unverified" | "confirmed" | "adjusted" | "rejected";
  verification_notes: string;
  severity?: SeverityInfo;
  original_image_url: string;
  annotated_image_url: string;
  created_at: string;
}

export interface InspectionImage {
  id: string;
  job: string;
  road: string | null;
  road_name: string;
  original_image: string;
  enhanced_image: string | null;
  annotated_image: string | null;
  image_width: number;
  image_height: number;
  perceptual_hash: string;
  is_duplicate_flag: boolean;
  quality_report: {
    width?: number;
    height?: number;
    quality_score?: number;
    brightness_mean?: number;
    sharpness_laplacian?: number;
    warnings?: string[];
  };
  frame_timestamp_sec: number | null;
  detections: DamageDetection[];
  created_at: string;
}

export interface DetectionJob {
  id: string;
  title: string;
  source_type: "image" | "batch" | "video";
  status: string;
  road: string | null;
  road_name: string;
  created_by_name: string;
  engine_mode: string;
  model_name: string;
  model_version: string;
  confidence_threshold: number;
  total_images: number;
  total_defects: number;
  notices: string[];
  images: InspectionImage[];
  created_at: string;
}

export interface Inspection {
  id: string;
  reference_code: string;
  road: string;
  road_code: string;
  road_name: string;
  ward_name: string;
  inspector: string | null;
  inspector_name: string;
  scheduled_date: string;
  completed_at: string | null;
  status: string;
  weather_condition: string;
  surface_observations: string;
  inspector_notes: string;
  summary: string;
  image_count: number;
}

export interface Contractor {
  id: string;
  name: string;
  registration_number: string;
  contact_person: string;
  phone: string;
  email: string;
  specialization: string;
  rating: number;
  active_crews: number;
  active_orders: number;
}

export interface WorkOrder {
  id: string;
  order_number: string;
  title: string;
  road: string;
  road_code: string;
  road_name: string;
  ward_name: string;
  contractor: string | null;
  contractor_name: string;
  assigned_team: string;
  status: string;
  priority_level: "critical" | "high" | "medium" | "low";
  priority_score: number;
  priority_explanation: string;
  estimated_cost_inr: string;
  actual_cost_inr: string | null;
  materials_required: string[];
  target_completion_date: string | null;
  completed_at: string | null;
  activities: { id: string; status_from: string; status_to: string; note: string; actor_name: string; created_at: string }[];
  evidence: { id: string; stage: string; photo: string; caption: string; created_at: string }[];
  created_at: string;
}

export interface PublicComplaint {
  id: string;
  tracking_number: string;
  reporter_name: string;
  reporter_email?: string;
  ward: string | null;
  ward_name: string;
  road: string | null;
  road_name: string;
  category_label: string;
  title: string;
  description: string;
  landmark: string;
  status: string;
  duplicate_tracking: string;
  public_response_note: string;
  feedback_rating: number | null;
  feedback_comment: string;
  photo: string | null;
  created_at: string;
}

export interface NotificationItem {
  id: string;
  notification_type: string;
  title: string;
  message: string;
  is_read: boolean;
  link_url: string;
  severity: string;
  created_at: string;
}

export interface DashboardOverview {
  demo_mode: boolean;
  kpis: {
    registered_roads: number;
    registered_segments: number;
    total_inspections: number;
    total_damages: number;
    critical_damages: number;
    pending_repairs: number;
    completed_repairs: number;
    open_complaints: number;
    avg_health_index: number;
    estimated_expenditure_inr: number;
    actual_expenditure_inr: number;
  };
  severity_distribution: { level: string; count: number }[];
  category_distribution: { defect_code: string; category__name: string; category__color_hex: string; count: number }[];
  ward_distribution: { ward_label: string; ward_number: number; road_count: number; damage_count: number; avg_health: number }[];
  monthly_detections: { month: string; count: number }[];
  monthly_inspections: { month: string; count: number }[];
  work_order_status: { status: string; count: number }[];
  recent_detections: {
    id: string;
    defect_code: string;
    category__name: string;
    confidence: number;
    road__road_code: string;
    road__name: string;
    severity_assessment__level: string;
    severity_assessment__score: number;
    measurement_source: string;
    created_at: string;
  }[];
}
