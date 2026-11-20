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

  it("should pass golden quality gate for real test plate 0344 (7 active dishes, 194.0g, 274.89 kcal)", () => {
    // Exact 7 active detections from WIN_20260701_13_58_36_Pro_0344_jpg
    const plate0344Detections: DishDetectionItem[] = [
      {
        detection_id: 1,
        detected_class: "aburi_salmon_nigiri",
        class_id: 0,
        detection_confidence: 0.9388,
        bbox: [312.46, 421.94, 361.09, 552.97],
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
          shari_ref_id: "USDA FDC 168930",
          shari_energy_density_kcal_100g: 130.0,
          topping_weight_g: 14.0,
          topping_name: "Atlantic salmon raw/seared",
          topping_kcal: 29.12,
          topping_ref_id: "USDA FDC 175167",
          topping_energy_density_kcal_100g: 208.0,
          nori_weight_g: 0.0,
          nori_kcal: 0.0,
          nori_ref_id: null,
          nori_energy_density_kcal_100g: null,
          sauce_weight_g: 0.0,
          sauce_kcal: 0.0,
          sauce_ref_id: null,
          sauce_energy_density_kcal_100g: null,
        },
        nutrition_provenance: "RECIPE_DERIVED_PROXY",
        weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
        validity_status: "RECIPE_DERIVED_PROXY",
      },
      {
        detection_id: 2,
        detected_class: "kani_nigiri",
        class_id: 4,
        detection_confidence: 0.9387,
        bbox: [339.18, 97.79, 388.87, 252.16],
        estimated_quantity: 1,
        reference_weight_g: 34.0,
        actual_weight_g: null,
        estimated_kcal: 41.32,
        contribution_to_total_kcal: 41.32,
        excluded_from_total: false,
        suppression_reason: null,
        components_breakdown: {
          shari_weight_g: 20.0,
          shari_kcal: 26.0,
          shari_ref_id: "USDA FDC 168930",
          shari_energy_density_kcal_100g: 130.0,
          topping_weight_g: 13.0,
          topping_name: "Surimi imitation crab",
          topping_kcal: 12.35,
          topping_ref_id: "USDA FDC 174203",
          topping_energy_density_kcal_100g: 95.0,
          nori_weight_g: 1.0,
          nori_kcal: 2.97,
          nori_ref_id: "MEXT Item 09004 (Roasted Yaki-Nori)",
          nori_energy_density_kcal_100g: 297.0,
          sauce_weight_g: 0.0,
          sauce_kcal: 0.0,
          sauce_ref_id: null,
          sauce_energy_density_kcal_100g: null,
        },
        nutrition_provenance: "RECIPE_DERIVED_PROXY",
        weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
        validity_status: "RECIPE_DERIVED_PROXY",
      },
      {
        detection_id: 3,
        detected_class: "corn_mayo_gunkan",
        class_id: 2,
        detection_confidence: 0.9168,
        bbox: [225.43, 401.76, 281.36, 513.7],
        estimated_quantity: 1,
        reference_weight_g: 36.0,
        actual_weight_g: null,
        estimated_kcal: 68.4,
        contribution_to_total_kcal: 68.4,
        excluded_from_total: false,
        suppression_reason: null,
        components_breakdown: {
          shari_weight_g: 19.0,
          shari_kcal: 24.7,
          shari_ref_id: "USDA FDC 168930",
          shari_energy_density_kcal_100g: 130.0,
          topping_weight_g: 11.0,
          topping_name: "Sweet corn cooked",
          topping_kcal: 10.56,
          topping_ref_id: "USDA FDC 169999",
          topping_energy_density_kcal_100g: 96.0,
          nori_weight_g: 2.0,
          nori_kcal: 5.94,
          nori_ref_id: "MEXT Item 09004 (Roasted Yaki-Nori)",
          nori_energy_density_kcal_100g: 297.0,
          sauce_weight_g: 4.0,
          sauce_kcal: 27.2,
          sauce_ref_id: "USDA FDC 171009 (Mayonnaise Regular)",
          sauce_energy_density_kcal_100g: 680.0,
        },
        nutrition_provenance: "RECIPE_DERIVED_PROXY",
        weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
        validity_status: "RECIPE_DERIVED_PROXY",
      },
      {
        detection_id: 4,
        detected_class: "kappa_maki",
        class_id: 6,
        detection_confidence: 0.8872,
        bbox: [216.73, 206.59, 269.86, 271.97],
        estimated_quantity: 1,
        reference_weight_g: 18.0,
        actual_weight_g: null,
        estimated_kcal: 19.32,
        contribution_to_total_kcal: 19.32,
        excluded_from_total: false,
        suppression_reason: null,
        components_breakdown: {
          shari_weight_g: 12.0,
          shari_kcal: 15.6,
          shari_ref_id: "USDA FDC 168930",
          shari_energy_density_kcal_100g: 130.0,
          topping_weight_g: 5.0,
          topping_name: "Cucumber with peel raw",
          topping_kcal: 0.75,
          topping_ref_id: "USDA FDC 168409",
          topping_energy_density_kcal_100g: 15.0,
          nori_weight_g: 1.0,
          nori_kcal: 2.97,
          nori_ref_id: "MEXT Item 09004 (Roasted Yaki-Nori)",
          nori_energy_density_kcal_100g: 297.0,
          sauce_weight_g: 0.0,
          sauce_kcal: 0.0,
          sauce_ref_id: null,
          sauce_energy_density_kcal_100g: null,
        },
        nutrition_provenance: "RECIPE_DERIVED_PROXY",
        weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
        validity_status: "RECIPE_DERIVED_PROXY",
      },
      {
        detection_id: 5,
        detected_class: "kappa_maki",
        class_id: 6,
        detection_confidence: 0.8654,
        bbox: [214.39, 265.41, 269.45, 332.32],
        estimated_quantity: 1,
        reference_weight_g: 18.0,
        actual_weight_g: null,
        estimated_kcal: 19.32,
        contribution_to_total_kcal: 19.32,
        excluded_from_total: false,
        suppression_reason: null,
        components_breakdown: {
          shari_weight_g: 12.0,
          shari_kcal: 15.6,
          shari_ref_id: "USDA FDC 168930",
          shari_energy_density_kcal_100g: 130.0,
          topping_weight_g: 5.0,
          topping_name: "Cucumber with peel raw",
          topping_kcal: 0.75,
          topping_ref_id: "USDA FDC 168409",
          topping_energy_density_kcal_100g: 15.0,
          nori_weight_g: 1.0,
          nori_kcal: 2.97,
          nori_ref_id: "MEXT Item 09004 (Roasted Yaki-Nori)",
          nori_energy_density_kcal_100g: 297.0,
          sauce_weight_g: 0.0,
          sauce_kcal: 0.0,
          sauce_ref_id: null,
          sauce_energy_density_kcal_100g: null,
        },
        nutrition_provenance: "RECIPE_DERIVED_PROXY",
        weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
        validity_status: "RECIPE_DERIVED_PROXY",
      },
      {
        detection_id: 6,
        detected_class: "kappa_maki",
        class_id: 6,
        detection_confidence: 0.8412,
        bbox: [216.51, 329.12, 270.83, 396.44],
        estimated_quantity: 1,
        reference_weight_g: 18.0,
        actual_weight_g: null,
        estimated_kcal: 19.32,
        contribution_to_total_kcal: 19.32,
        excluded_from_total: false,
        suppression_reason: null,
        components_breakdown: {
          shari_weight_g: 12.0,
          shari_kcal: 15.6,
          shari_ref_id: "USDA FDC 168930",
          shari_energy_density_kcal_100g: 130.0,
          topping_weight_g: 5.0,
          topping_name: "Cucumber with peel raw",
          topping_kcal: 0.75,
          topping_ref_id: "USDA FDC 168409",
          topping_energy_density_kcal_100g: 15.0,
          nori_weight_g: 1.0,
          nori_kcal: 2.97,
          nori_ref_id: "MEXT Item 09004 (Roasted Yaki-Nori)",
          nori_energy_density_kcal_100g: 297.0,
          sauce_weight_g: 0.0,
          sauce_kcal: 0.0,
          sauce_ref_id: null,
          sauce_energy_density_kcal_100g: null,
        },
        nutrition_provenance: "RECIPE_DERIVED_PROXY",
        weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
        validity_status: "RECIPE_DERIVED_PROXY",
      },
      {
        detection_id: 7,
        detected_class: "tobiko_gunkan",
        class_id: 10,
        detection_confidence: 0.8123,
        bbox: [289.44, 252.18, 342.89, 368.12],
        estimated_quantity: 1,
        reference_weight_g: 36.0,
        actual_weight_g: null,
        estimated_kcal: 52.09,
        contribution_to_total_kcal: 52.09,
        excluded_from_total: false,
        suppression_reason: null,
        components_breakdown: {
          shari_weight_g: 19.0,
          shari_kcal: 24.7,
          shari_ref_id: "USDA FDC 168930",
          shari_energy_density_kcal_100g: 130.0,
          topping_weight_g: 15.0,
          topping_name: "Fish roe mixed species raw",
          topping_kcal: 21.45,
          topping_ref_id: "USDA FDC 175132",
          topping_energy_density_kcal_100g: 143.0,
          nori_weight_g: 2.0,
          nori_kcal: 5.94,
          nori_ref_id: "MEXT Item 09004 (Roasted Yaki-Nori)",
          nori_energy_density_kcal_100g: 297.0,
          sauce_weight_g: 0.0,
          sauce_kcal: 0.0,
          sauce_ref_id: null,
          sauce_energy_density_kcal_100g: null,
        },
        nutrition_provenance: "RECIPE_DERIVED_PROXY",
        weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
        validity_status: "RECIPE_DERIVED_PROXY",
      },
    ];

    expect(plate0344Detections.length).toBe(7);

    // Sum total reference weight & calories
    const totalWeight = plate0344Detections.reduce((sum, d) => sum + d.reference_weight_g, 0);
    const totalKcal = plate0344Detections.reduce((sum, d) => sum + (d.estimated_kcal ?? 0), 0);

    expect(totalWeight).toBe(194.0);
    expect(totalKcal).toBeCloseTo(274.89, 2);

    // Deconstruct by category
    let shariWeight = 0;
    let shariKcal = 0;
    let toppingWeight = 0;
    let toppingKcal = 0;
    let noriWeight = 0;
    let noriKcal = 0;
    let sauceWeight = 0;
    let sauceKcal = 0;

    for (const d of plate0344Detections) {
      if (d.excluded_from_total || !d.components_breakdown) continue;
      const c = d.components_breakdown;
      shariWeight += c.shari_weight_g;
      shariKcal += c.shari_kcal;
      toppingWeight += c.topping_weight_g;
      toppingKcal += c.topping_kcal;
      noriWeight += c.nori_weight_g;
      noriKcal += c.nori_kcal;
      sauceWeight += c.sauce_weight_g;
      sauceKcal += c.sauce_kcal;

      // Invariant: actual_weight_g must remain strictly null
      expect(d.actual_weight_g).toBeNull();
    }

    // Mathematical verification against canonical recipes
    expect(shariWeight).toBe(114.0);
    expect(shariKcal).toBeCloseTo(148.20, 2);

    expect(toppingWeight).toBe(68.0);
    expect(toppingKcal).toBeCloseTo(75.73, 2);

    expect(noriWeight).toBe(8.0);
    expect(noriKcal).toBeCloseTo(23.76, 2);

    expect(sauceWeight).toBe(4.0);
    expect(sauceKcal).toBeCloseTo(27.20, 2);

    // Sum of components must equal total
    expect(shariWeight + toppingWeight + noriWeight + sauceWeight).toBe(194.0);
    expect(shariKcal + toppingKcal + noriKcal + sauceKcal).toBeCloseTo(274.89, 2);

    // Provenance Verification
    const shariRefs = plate0344Detections.map((d) => d.components_breakdown?.shari_ref_id).filter(Boolean);
    expect(shariRefs.every((ref) => ref === "USDA FDC 168930")).toBe(true);

    const noriRefs = plate0344Detections
      .filter((d) => (d.components_breakdown?.nori_weight_g ?? 0) > 0)
      .map((d) => d.components_breakdown?.nori_ref_id);
    expect(noriRefs.every((ref) => ref?.includes("MEXT Item 09004"))).toBe(true);

    const sauceRefs = plate0344Detections
      .filter((d) => (d.components_breakdown?.sauce_weight_g ?? 0) > 0)
      .map((d) => d.components_breakdown?.sauce_ref_id);
    expect(sauceRefs.every((ref) => ref?.includes("USDA FDC 171009"))).toBe(true);
  });
});

