/** Severity classification thresholds and display helpers. */

export type SeverityBand = "critical" | "high" | "medium" | "low";

export function classifySeverityScore(score: number): SeverityBand {
  if (score >= 75) return "critical";
  if (score >= 55) return "high";
  if (score >= 32) return "medium";
  return "low";
}

export function measurementBadgeLabel(source?: string): string {
  return source === "field_verified" ? "Field-Verified" : "Image-Estimated";
}

export function severityActionHint(band: SeverityBand): string {
  switch (band) {
    case "critical":
      return "Immediate dispatch & safety signage";
    case "high":
      return "Prioritize in current weekly cycle";
    case "medium":
      return "Schedule planned maintenance";
    default:
      return "Monitor during next routine survey";
  }
}
