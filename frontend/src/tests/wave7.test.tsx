import { describe, expect, it, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { FilterPill } from "@/components/ui/FilterPill";
import { ProgressBar } from "@/components/ui/ProgressBar";
import { KeyValueList } from "@/components/ui/KeyValueList";
import { TransparencyBanner } from "@/components/ui/TransparencyBanner";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import { DataTableEmpty } from "@/components/ui/DataTableEmpty";
import { hasAllowedImageExtension, isValidIndianPhone, isValidRoadCode, isWithinIndiaBounds } from "@/utilities/validation";
import { scoreToPriorityTier, targetSlaLabel } from "@/utilities/priority";
import { classifySeverityScore, measurementBadgeLabel, severityActionHint } from "@/utilities/severity";
import { readStorageJson, removeStorageKey, writeStorageJson } from "@/utilities/storage";

describe("Wave 7 RoadEye UI, Utilities & Validators", () => {
  it("validates road codes, Indian phones, India coordinates, and extensions", () => {
    expect(isValidRoadCode("RD-W12-001")).toBe(true);
    expect(isValidRoadCode("INVALID")).toBe(false);
    expect(isValidIndianPhone("+91 9848012345")).toBe(true);
    expect(isWithinIndiaBounds(17.43, 78.41)).toBe(true);
    expect(isWithinIndiaBounds(10.0, 10.0)).toBe(false);
    expect(hasAllowedImageExtension("pothole.WEBP")).toBe(true);
    expect(hasAllowedImageExtension("shell.exe")).toBe(false);
  });

  it("classifies priority tiers, severity bands, and storage helpers", () => {
    expect(scoreToPriorityTier(80)).toBe("critical");
    expect(targetSlaLabel("critical")).toContain("2 days");
    expect(classifySeverityScore(60)).toBe("high");
    expect(measurementBadgeLabel("field_verified")).toBe("Field-Verified");
    expect(severityActionHint("medium")).toContain("Schedule");
    expect(writeStorageJson("re_test", { ok: true })).toBe(true);
    expect(readStorageJson("re_test", { ok: false }).ok).toBe(true);
    removeStorageKey("re_test");
  });

  it("renders interactive and accessible UI components", () => {
    const onToggle = vi.fn();
    const onConfirm = vi.fn();
    render(
      <>
        <FilterPill active label="Critical" count={4} onClick={onToggle} />
        <ProgressBar value={72} label="Road Health" />
        <KeyValueList items={[{ label: "Ward", value: "W12 Banjara Hills" }]} />
        <TransparencyBanner message="Image dimensions are estimates." />
        <ConfirmDialog open title="Deactivate User" description="Are you sure?" onConfirm={onConfirm} onCancel={() => {}} />
        <table><tbody><DataTableEmpty colSpan={3} /></tbody></table>
      </>
    );
    fireEvent.click(screen.getByRole("button", { name: /Critical/i }));
    expect(onToggle).toHaveBeenCalledTimes(1);
    expect(screen.getByRole("progressbar", { name: "Road Health" })).toHaveAttribute("aria-valuenow", "72");
    expect(screen.getByText("W12 Banjara Hills")).toBeInTheDocument();
    expect(screen.getByRole("note")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Confirm" }));
    expect(onConfirm).toHaveBeenCalledTimes(1);
    expect(screen.getByText(/No matching records/i)).toBeInTheDocument();
  });
});
