/** Centralized RoadEye editorial visualization palette tokens for Recharts & Leaflet. */

export const ROADEYE_PALETTE = {
  forestDeep: "#102B20",
  forestMid: "#17392B",
  forestSoft: "#2A5542",
  ivory: "#F5F2E9",
  cream: "#FAF8F2",
  terracotta: "#C8794B",
  copper: "#B76D45",
  rust: "#A64B2A",
  sage: "#A8B7A3",
  charcoal: "#272B27",
} as const;

export const SEVERITY_HEX: Record<string, string> = {
  critical: ROADEYE_PALETTE.rust,
  high: ROADEYE_PALETTE.terracotta,
  medium: "#C8A06A",
  low: ROADEYE_PALETTE.sage,
};

export function healthColorHex(score: number): string {
  if (score >= 75) return ROADEYE_PALETTE.forestMid;
  if (score >= 58) return ROADEYE_PALETTE.terracotta;
  return ROADEYE_PALETTE.rust;
}
