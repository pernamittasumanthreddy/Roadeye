import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { StatusTimeline } from "@/components/ui/StatusTimeline";
import { StatCard } from "@/components/ui/StatCard";

describe("RoadEye Display Components", () => {
  it("renders StatusTimeline steps with accessible label", () => {
    render(
      <StatusTimeline
        steps={[
          { key: "reported", label: "Reported Damage", done: true, meta: "28 Dec" },
          { key: "verified", label: "Engineer Verified", done: false, active: true },
          { key: "closed", label: "Closed", done: false },
        ]}
      />
    );
    expect(screen.getByLabelText("Workflow status timeline")).toBeInTheDocument();
    expect(screen.getByText("Engineer Verified")).toBeInTheDocument();
  });

  it("renders StatCard in light and dark variants", () => {
    render(
      <>
        <StatCard label="Open Work Orders" value={14} sublabel="Across 6 wards" />
        <StatCard label="Health Index" value="72.4" tone="dark" />
      </>
    );
    expect(screen.getByText("Open Work Orders")).toBeInTheDocument();
    expect(screen.getByText("14")).toBeInTheDocument();
    expect(screen.getByText("72.4")).toBeInTheDocument();
  });
});
