import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";
import { BrandLogo } from "@/components/BrandLogo";
import { ErrorBoundary } from "@/components/ui/ErrorBoundary";
import { Badge, SectionHeader, severityVariant } from "@/components/ui/Primitives";
import { QualityDiagnosticsCard } from "@/components/ui/QualityDiagnosticsCard";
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

  it("renders SectionHeader and QualityDiagnosticsCard", () => {
    render(
      <>
        <SectionHeader eyebrow="Module 02" title="Detection Studio" subtitle="Local CV analysis" />
        <QualityDiagnosticsCard
          report={{ width: 1280, height: 720, quality_score: 92, brightness_mean: 118, sharpness_laplacian: 310, warnings: [] }}
          perceptualHash="0f1e2d3c4b5a6978"
        />
      </>
    );
    expect(screen.getByText("Detection Studio")).toBeInTheDocument();
    expect(screen.getByText(/Score 92\/100/i)).toBeInTheDocument();
    expect(screen.getByText("0f1e2d3c4b5a6978")).toBeInTheDocument();
  });

  it("renders children inside ErrorBoundary normally", () => {
    render(
      <ErrorBoundary>
        <div>Healthy View</div>
      </ErrorBoundary>
    );
    expect(screen.getByText("Healthy View")).toBeInTheDocument();
  });
});
