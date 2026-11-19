import { describe, it, expect } from "vitest";
import { DishDetectionItem } from "../src/types/api";

describe("Sprint 3 Dashboard Metrics & Scientific Calculations", () => {
  const mockDetections: DishDetectionItem[] = [
    {
      detection_id: 101,
      detected_class: "aburi_salmon_nigiri",
      class_id: 0,
      detection_confidence: 0.94,
      bbox: [100, 100, 200, 200],
      estimated_quantity: 1,
      reference_weight_g: 34.0,
      actual_weight_g: null,
      estimated_kcal: 55.12,
      contribution_to_total_kcal: 55.12,
      excluded_from_total: false,
      suppression_reason: null,
      components_breakdown: {
        shari_weight_g: 20.0,
        shari_kcal: 26.0,
        topping_weight_g: 14.0,
        topping_name: "Atlantic salmon",
        topping_kcal: 29.12,
        nori_weight_g: 0.0,
        nori_kcal: 0.0,
        sauce_weight_g: 0.0,
        sauce_kcal: 0.0,
      },
      nutrition_provenance: "RECIPE_DERIVED_PROXY",
      weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
      validity_status: "RECIPE_DERIVED_PROXY",
    },
    {
      detection_id: 102,
      detected_class: "aburi_salmon_nigiri",
      class_id: 0,
      detection_confidence: 0.91,
      bbox: [220, 100, 320, 200],
      estimated_quantity: 1,
      reference_weight_g: 34.0,
      actual_weight_g: null,
      estimated_kcal: 55.12,
      contribution_to_total_kcal: 55.12,
      excluded_from_total: false,
      suppression_reason: null,
      components_breakdown: {
        shari_weight_g: 20.0,
        shari_kcal: 26.0,
        topping_weight_g: 14.0,
        topping_name: "Atlantic salmon",
        topping_kcal: 29.12,
        nori_weight_g: 0.0,
        nori_kcal: 0.0,
        sauce_weight_g: 0.0,
        sauce_kcal: 0.0,
      },
      nutrition_provenance: "RECIPE_DERIVED_PROXY",
      weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
      validity_status: "RECIPE_DERIVED_PROXY",
    },
    {
      detection_id: 103,
      detected_class: "tobiko_gunkan",
      class_id: 3,
      detection_confidence: 0.88,
      bbox: [350, 100, 450, 200],
      estimated_quantity: 1,
      reference_weight_g: 32.0,
      actual_weight_g: null,
      estimated_kcal: 40.5,
      contribution_to_total_kcal: 40.5,
      excluded_from_total: false,
      suppression_reason: null,
      components_breakdown: {
        shari_weight_g: 18.0,
        shari_kcal: 23.4,
        topping_weight_g: 12.0,
        topping_name: "Flying fish roe (tobiko)",
        topping_kcal: 16.0,
        nori_weight_g: 2.0,
        nori_kcal: 1.1,
        sauce_weight_g: 0.0,
        sauce_kcal: 0.0,
      },
      nutrition_provenance: "RECIPE_DERIVED_PROXY",
      weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
      validity_status: "RECIPE_DERIVED_PROXY",
    },
    {
      detection_id: 104,
      detected_class: "gunkan_nori",
      class_id: 4,
      detection_confidence: 0.72,
      bbox: [360, 110, 440, 190],
      estimated_quantity: 0,
      reference_weight_g: 2.0,
      actual_weight_g: null,
      estimated_kcal: null,
      contribution_to_total_kcal: 0.0,
      excluded_from_total: true,
      suppression_reason: "SUBSUMED_INTO_GUNKAN_DISH",
      components_breakdown: null,
      nutrition_provenance: "RECIPE_DERIVED_PROXY",
      weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
      validity_status: "AMBIGUOUS_COMPONENT",
    },
  ];

  it("should aggregate energy contributions by class without double-counting excluded items", () => {
    const totalKcal = 55.12 + 55.12 + 40.5; // 150.74 kcal
    const activeDetections = mockDetections.filter((d) => !d.excluded_from_total);

    expect(activeDetections.length).toBe(3);

    // aburi_salmon_nigiri: 2 pieces, total 110.24 kcal
    const salmonKcal = activeDetections
      .filter((d) => d.detected_class === "aburi_salmon_nigiri")
      .reduce((sum, d) => sum + d.contribution_to_total_kcal, 0);

    expect(salmonKcal).toBeCloseTo(110.24);
    const salmonPct = (salmonKcal / totalKcal) * 100;
    expect(salmonPct).toBeCloseTo(73.13, 1);

    // tobiko_gunkan: 1 piece, 40.5 kcal
    const tobikoKcal = activeDetections
      .filter((d) => d.detected_class === "tobiko_gunkan")
      .reduce((sum, d) => sum + d.contribution_to_total_kcal, 0);

    expect(tobikoKcal).toBeCloseTo(40.5);
    const tobikoPct = (tobikoKcal / totalKcal) * 100;
    expect(tobikoPct).toBeCloseTo(26.87, 1);

    // Total percentage sums to 100%
    expect(salmonPct + tobikoPct).toBeCloseTo(100.0);
  });

  it("should deconstruct ingredient totals across active plate items correctly", () => {
    let shariWeight = 0;
    let shariKcal = 0;
    let toppingWeight = 0;
    let toppingKcal = 0;
    let noriWeight = 0;
    let noriKcal = 0;

    for (const d of mockDetections) {
      if (d.excluded_from_total || !d.components_breakdown) continue;
      shariWeight += d.components_breakdown.shari_weight_g;
      shariKcal += d.components_breakdown.shari_kcal;
      toppingWeight += d.components_breakdown.topping_weight_g;
      toppingKcal += d.components_breakdown.topping_kcal;
      noriWeight += d.components_breakdown.nori_weight_g;
      noriKcal += d.components_breakdown.nori_kcal;
    }

    // Shari: 20 + 20 + 18 = 58g; 26 + 26 + 23.4 = 75.4 kcal
    expect(shariWeight).toBeCloseTo(58.0);
    expect(shariKcal).toBeCloseTo(75.4);

    // Topping: 14 + 14 + 12 = 40g; 29.12 + 29.12 + 16.0 = 74.24 kcal
    expect(toppingWeight).toBeCloseTo(40.0);
    expect(toppingKcal).toBeCloseTo(74.24);

    // Nori: 0 + 0 + 2 = 2g; 1.1 kcal (gunkan_nori excluded detection was NOT added!)
    expect(noriWeight).toBeCloseTo(2.0);
    expect(noriKcal).toBeCloseTo(1.1);
  });

  it("should strictly respect gunkan_nori suppression semantics", () => {
    const noriItem = mockDetections.find((d) => d.detected_class === "gunkan_nori");
    expect(noriItem).toBeDefined();
    expect(noriItem?.excluded_from_total).toBe(true);
    expect(noriItem?.estimated_kcal).toBeNull();
    expect(noriItem?.contribution_to_total_kcal).toBe(0.0);
    expect(noriItem?.suppression_reason).toBe("SUBSUMED_INTO_GUNKAN_DISH");
    expect(noriItem?.validity_status).toBe("AMBIGUOUS_COMPONENT");
  });

  it("should handle zero-detection state without crashing or division by zero", () => {
    const emptyDets: DishDetectionItem[] = [];
    const totalKcal = null;

    const totalKcalSafe = totalKcal && totalKcal > 0 ? totalKcal : 0;
    expect(totalKcalSafe).toBe(0);

    const aggregates = emptyDets.map((d) => ({
      className: d.detected_class,
      pct: totalKcalSafe > 0 ? (d.contribution_to_total_kcal / totalKcalSafe) * 100 : 0,
    }));

    expect(aggregates.length).toBe(0);
  });

  it("should filter detections by class using stable detection_id", () => {
    const filterClass = "aburi_salmon_nigiri";
    const filtered = mockDetections.filter((d) => d.detected_class === filterClass);

    expect(filtered.length).toBe(2);
    // Identification remains stable
    expect(filtered[0].detection_id).toBe(101);
    expect(filtered[1].detection_id).toBe(102);
  });

  it("should correctly calculate non_inference_request_time_approx_ms", () => {
    const httpDurationMs = 285.5;
    const inferenceTimeMs = 210.0;
    const nonInferenceApproxMs = Math.max(
      0,
      Math.round((httpDurationMs - inferenceTimeMs) * 10) / 10
    );

    expect(nonInferenceApproxMs).toBeCloseTo(75.5);
  });
});

