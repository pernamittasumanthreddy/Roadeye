import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { BrandLogo } from "@/components/BrandLogo";
import { Badge, severityVariant } from "@/components/ui/Primitives";
import { formatINR, humanize } from "@/utilities/cn";

describe("RoadEye UI Primitives & Utilities", () => {
  it("renders RoadEye brand logo cleanly", () => {
    render(<BrandLogo />);
    expect(screen.getByText(/Road/i)).toBeInTheDocument();
    expect(screen.getByText(/Eye/i)).toBeInTheDocument();
  });

  it("maps severity levels to visual variants", () => {
    expect(severityVariant("critical")).toBe("critical");
    expect(severityVariant("high")).toBe("high");
    expect(severityVariant("low")).toBe("low");
    expect(severityVariant("unknown")).toBe("neutral");
  });

  it("renders Badge text and formats INR currency", () => {
    render(<Badge variant="critical">Critical</Badge>);
    expect(screen.getByText("Critical")).toBeInTheDocument();
    expect(formatINR(125000)).toContain("1,25,000");
    expect(humanize("alligator_crack")).toBe("Alligator Crack");
  });
});
