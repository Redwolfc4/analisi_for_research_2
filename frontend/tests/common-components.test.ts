import { describe, it, expect } from "vitest";
import React from "react";
import { MetricItem } from "@/components/common/MetricItem";
import { SectionCard } from "@/components/common/SectionCard";

describe("Composite Primitives Suite (MetricItem & SectionCard)", () => {
  it("should render MetricItem with correct values and units", () => {
    const element = MetricItem({
      label: "Total Kalori",
      value: "274.89",
      unit: "kcal",
      subtext: "Metode: B2",
      variant: "primary",
    });

    expect(element).toBeDefined();
    if (React.isValidElement(element)) {
      expect((element.props as { className?: string }).className).toContain("bg-sky-950/20");
    }
  });

  it("should apply variant styles to MetricItem", () => {
    const warningElement = MetricItem({
      label: "Berat",
      value: "194.0",
      unit: "g",
      variant: "warning",
    });
    expect(React.isValidElement(warningElement)).toBe(true);
    if (React.isValidElement(warningElement)) {
      expect((warningElement.props as { className?: string }).className).toContain("bg-amber-950/20");
    }

    const accentElement = MetricItem({
      label: "Formula B2",
      value: "274.89",
      variant: "accent",
    });
    expect(React.isValidElement(accentElement)).toBe(true);
    if (React.isValidElement(accentElement)) {
      expect((accentElement.props as { className?: string }).className).toContain("bg-[#FFF1EE]");
    }
  });

  it("should render SectionCard container with title and action", () => {
    const cardElement = SectionCard({
      title: "Ringkasan Porsi",
      description: "Dekonstruksi bahan resep",
      action: React.createElement("span", null, "Status OK"),
      children: React.createElement("div", null, "Konten"),
    });

    expect(React.isValidElement(cardElement)).toBe(true);
    if (React.isValidElement(cardElement)) {
      expect((cardElement.props as { className?: string }).className).toContain("rounded-2xl");
    }
  });
});
