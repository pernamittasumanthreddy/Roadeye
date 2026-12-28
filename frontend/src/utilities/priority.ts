/** Priority tier display metadata aligned with backend compute_repair_priority. */

export type PriorityTier = "critical" | "high" | "medium" | "low";

export const PRIORITY_SLA_DAYS: Record<PriorityTier, number> = {
  critical: 2,
  high: 7,
  medium: 21,
  low: 45,
};

export function scoreToPriorityTier(score: number): PriorityTier {
  if (score >= 74) return "critical";
  if (score >= 54) return "high";
  if (score >= 34) return "medium";
  return "low";
}

export function targetSlaLabel(tier: PriorityTier): string {
  return `Target SLA: ${PRIORITY_SLA_DAYS[tier]} day${PRIORITY_SLA_DAYS[tier] === 1 ? "" : "s"}`;
}
