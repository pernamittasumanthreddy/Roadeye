"""Shared constants, defect taxonomy, and palette tokens for RoadEye AI Engine."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DefectClassSpec:
    code: str
    name: str
    short_label: str
    base_severity_weight: float
    bbox_bgr: tuple[int, int, int]
    description: str


# Note: OpenCV uses BGR channel ordering.
# Colors are derived from the RoadEye editorial palette (terracotta, copper, forest green, sage).
DEFECT_CLASSES: dict[str, DefectClassSpec] = {
    "pothole": DefectClassSpec(
        code="pothole",
        name="Pothole",
        short_label="Pothole",
        base_severity_weight=0.95,
        bbox_bgr=(75, 121, 200),  # #C8794B terracotta
        description="Localized bowl-shaped cavity where asphalt and base aggregate are lost.",
    ),
    "longitudinal_crack": DefectClassSpec(
        code="longitudinal_crack",
        name="Longitudinal Road Crack",
        short_label="Long. Crack",
        base_severity_weight=0.58,
        bbox_bgr=(69, 109, 183),  # #B76D45 muted copper
        description="Fractures running roughly parallel to the direction of traffic flow.",
    ),
    "transverse_crack": DefectClassSpec(
        code="transverse_crack",
        name="Transverse Road Crack",
        short_label="Trans. Crack",
        base_severity_weight=0.55,
        bbox_bgr=(92, 130, 165),  # warm ochre-copper
        description="Fractures running perpendicular to the pavement centerline.",
    ),
    "alligator_crack": DefectClassSpec(
        code="alligator_crack",
        name="Alligator / Fatigue Crack",
        short_label="Alligator",
        base_severity_weight=0.88,
        bbox_bgr=(52, 82, 178),  # deep terracotta-rust
        description="Interconnected polygonal cracking caused by repeated structural load fatigue.",
    ),
    "surface_deterioration": DefectClassSpec(
        code="surface_deterioration",
        name="Surface Deterioration",
        short_label="Ravelling",
        base_severity_weight=0.62,
        bbox_bgr=(115, 148, 126),  # warm sage-olive
        description="Progressive weathering, ravelling, and coarse aggregate loss.",
    ),
    "edge_damage": DefectClassSpec(
        code="edge_damage",
        name="Road Edge Damage",
        short_label="Edge Break",
        base_severity_weight=0.72,
        bbox_bgr=(63, 105, 146),  # earthy bronze
        description="Shoulder drop-off or crumbling asphalt along carriageway borders.",
    ),
    "uneven_surface": DefectClassSpec(
        code="uneven_surface",
        name="Uneven Road Surface",
        short_label="Uneven",
        base_severity_weight=0.65,
        bbox_bgr=(102, 135, 110),  # muted forest sage
        description="Rutting, corrugation, or settlement causing ride-quality loss.",
    ),
    "waterlogging": DefectClassSpec(
        code="waterlogging",
        name="Waterlogging Indicator",
        short_label="Waterlog",
        base_severity_weight=0.78,
        bbox_bgr=(85, 98, 62),  # deep slate-moss (no bright neon blue)
        description="Standing water accumulation accelerating sub-base erosion.",
    ),
    "damaged_marking": DefectClassSpec(
        code="damaged_marking",
        name="Damaged Road Marking",
        short_label="Marking",
        base_severity_weight=0.35,
        bbox_bgr=(163, 183, 168),  # #A8B7A3 sage green
        description="Faded, peeled, or obstructed lane lines, crosswalks, or edge stripes.",
    ),
    "other_defect": DefectClassSpec(
        code="other_defect",
        name="Configurable Other Defect",
        short_label="Other",
        base_severity_weight=0.50,
        bbox_bgr=(90, 95, 88),  # neutral charcoal-moss
        description="Utility patch failures, debris, manhole depressions, or custom classes.",
    ),
}

DEFAULT_CAMERA_WIDTH_METERS = 3.5
CALIBRATION_DISCLAIMER = (
    "Dimensions derived from uncalibrated monocular imagery are estimates only "
    "and must be verified on-site before work-order billing."
)

SEVERITY_THRESHOLDS = {
    "critical": 75.0,
    "high": 55.0,
    "medium": 32.0,
    "low": 0.0,
}

# Standard Indian municipal road importance multipliers
ROAD_IMPORTANCE_WEIGHTS = {
    "national_highway": 1.00,
    "state_highway": 0.92,
    "arterial": 0.88,
    "sub_arterial": 0.78,
    "collector": 0.65,
    "local": 0.50,
    "service": 0.42,
}
