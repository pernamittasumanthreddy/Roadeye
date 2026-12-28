import { describe, expect, it } from "vitest";
import { escapeCsvCell, rowsToCsv } from "@/utilities/csvExport";
import { formatDistanceKm, formatPercent, formatShortDate, truncateText } from "@/utilities/formatters";
import { healthColorHex, ROADEYE_PALETTE, SEVERITY_HEX } from "@/utilities/chartTheme";

describe("RoadEye Frontend Utilities", () => {
  it("escapes CSV cells and joins rows cleanly", () => {
    expect(escapeCsvCell('Road "A", Ward 12')).toBe('"Road ""A"", Ward 12"');
    const csv = rowsToCsv(["Code", "Name"], [["RD-1", "Main, Rd"]]);
    expect(csv).toBe('Code,Name\nRD-1,"Main, Rd"');
  });

  it("formats dates, distances, percentages, and truncation", () => {
    expect(formatDistanceKm(0.45)).toBe("450 m");
    expect(formatDistanceKm(3.214)).toBe("3.21 km");
    expect(formatPercent(0.843, 1)).toBe("84.3%");
    expect(truncateText("Short text", 20)).toBe("Short text");
    expect(truncateText("A very long road description exceeding limit", 15)).toMatch(/…$/);
    expect(formatShortDate("2026-12-28")).toContain("2026");
  });

  it("maps health and severity tokens to RoadEye palette", () => {
    expect(healthColorHex(82)).toBe(ROADEYE_PALETTE.forestMid);
    expect(healthColorHex(62)).toBe(ROADEYE_PALETTE.terracotta);
    expect(healthColorHex(40)).toBe(ROADEYE_PALETTE.rust);
    expect(SEVERITY_HEX.critical).toBe(ROADEYE_PALETTE.rust);
  });
});
