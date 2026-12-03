import { describe, it, expect } from "vitest";
import { InferenceResponse } from "../src/types/api";
import { serializeInferenceToJson } from "../src/lib/export/export-json-serializer";
import {
  formatDetectionsToCsv,
  escapeCsvCell,
  sanitizeForCsvFormulaInjection,
  CSV_RESEARCH_HEADERS,
} from "../src/lib/export/export-csv-formatter";
import {
  computeSha256,
  generateExportId,
  buildExperimentManifest,
  bundleExperimentExport,
} from "../src/lib/export/export-manifest-builder";

describe("Sprint 4.1 Research Export & Provenance Quality Gate", () => {
  const mockInference: InferenceResponse = {
    status: "SUCCESS",
    summary: {
      total_pieces_detected: 2,
      total_estimated_weight_g: 68.0,
      total_estimated_kcal: 110.24,
      baseline_method: "B2",
      execution_status: "SUCCESS",
      estimate_type: "RECIPE_DERIVED_PROXY",
      empirical_validation_status: "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
      has_unverified_assumptions: true,
      has_missing_references: false,
      ground_truth_status: "proxy_baseline_heuristic_not_ground_truth",
    },
    detections: [
      {
        detection_id: 1,
        detected_class: "aburi_salmon_nigiri",
        class_id: 0,
        detection_confidence: 0.94,
        bbox: [100.5, 120.2, 250.8, 300.4],
        estimated_quantity: 1,
        reference_weight_g: 34.0,
        actual_weight_g: null, // STRICT INVARIANT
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
        detected_class: "=HYPERLINK(\"http://malicious.site\",\"Click\")", // Injection attack test
        class_id: 4,
        detection_confidence: 0.88,
        bbox: [260.0, 130.0, 390.0, 280.0],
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
          topping_weight_g: 13.0,
          topping_name: "Surimi imitation crab",
          topping_kcal: 12.35,
          topping_ref_id: "USDA FDC 174203",
          topping_energy_density_kcal_100g: 95.0,
          nori_weight_g: 1.0,
          nori_kcal: 2.97,
          nori_ref_id: "MEXT Item 09004 (Roasted Yaki-Nori)",
          nori_energy_density_kcal_100g: 297.0,
          sauce_weight_g: 4.0,
          sauce_kcal: 27.20,
          sauce_ref_id: "USDA FDC 171009 (Mayonnaise Regular)",
          sauce_energy_density_kcal_100g: 680.0,
        },
        nutrition_provenance: "RECIPE_DERIVED_PROXY",
        weight_provenance: "UNVERIFIED_PORTION_ASSUMPTION",
        validity_status: "RECIPE_DERIVED_PROXY",
      },
    ],
    baseline_comparison: {
      b0_direct_total_kcal: 110.0,
      b0_coverage_pieces: "2/2",
      b0_status: "COMPLETE_PLATE_COVERAGE",
      b1_composite_total_kcal: 110.24,
      b1_status: "DERIVED_FROM_B2",
      b2_deconstructed_total_kcal: 110.24,
      b2_status: "RECIPE_DERIVED_PROXY",
    },
    image_metadata: {
      filename: "test_sushi.jpg",
      width: 640,
      height: 640,
      channels: 3,
      inference_time_ms: 45.2,
    },
    parameters: {
      model_id: "E11_B_hard_negative_200",
      model_name: "YOLOv8n E11-B Unified 21-Class (Hard Negative Remediation)",
      model_architecture: "YOLOv8n",
      model_checkpoint: "backend/runs/sushi/E11_B_hard_negative_200/weights/best.pt",
      checkpoint_sha256: "95758a87106d2af633431b7e77e83540dc1d5c1849d4d013432f74ca80894583",
      schema_path: "backend/data/schemas/usda_verified_nutrition_reference_v4.csv",
      baseline_method: "B2",
      conf_thresh: 0.30,
      iou_thresh: 0.55,
      containment_thresh: 0.4,
    },
    client_performance: {
      inference_time_ms: 45.2,
      http_duration_ms: 120.5,
      non_inference_request_time_approx_ms: 75.3,
    },
    warnings: [],
  };

  it("should verify verified model identity YOLOv8n in JSON export", () => {
    const jsonStr = serializeInferenceToJson(mockInference, "2026-11-19T05:00:00.000Z");
    const parsed = JSON.parse(jsonStr);

    expect(parsed.schema_version).toBe("sushi_ai_research_v1");
    expect(parsed.source_pipeline).toContain("YOLOv8n");
    expect(parsed.source_pipeline).not.toContain("YOLOv11x");
    expect(parsed.inference.detections[0].actual_weight_g).toBeNull();
    expect(parsed.inference.detections[0].suppression_reason).toBeNull();
  });

  it("should format detections to CSV with granular provenance IDs and formula injection protection", () => {
    const csv = formatDetectionsToCsv(mockInference.detections);
    const lines = csv.split("\r\n");

    // Header validation
    expect(lines[0]).toBe(CSV_RESEARCH_HEADERS.join(","));
    expect(lines[0]).toContain("shari_ref_id");
    expect(lines[0]).toContain("topping_ref_id");
    expect(lines[0]).toContain("nori_ref_id");
    expect(lines[0]).toContain("sauce_ref_id");

    // Row 1 (valid item)
    const row1 = lines[1];
    expect(row1).toContain("aburi_salmon_nigiri");
    expect(row1).toContain("USDA FDC 168930");
    expect(row1).toContain("USDA FDC 175167");

    // Row 2 (injection vector '=HYPERLINK' prefixed with quote, nori & sauce provenance)
    const row2 = lines[2];
    expect(row2).toContain("'=HYPERLINK");
    expect(row2).toContain("MEXT Item 09004");
    expect(row2).toContain("USDA FDC 171009");
  });

  it("should sanitize cell strings for CSV injection vectors", () => {
    expect(sanitizeForCsvFormulaInjection("=1+1")).toBe("'=1+1");
    expect(sanitizeForCsvFormulaInjection("+CMD")).toBe("'+CMD");
    expect(sanitizeForCsvFormulaInjection("-2*3")).toBe("'-2*3");
    expect(sanitizeForCsvFormulaInjection("@SUM(A1:A10)")).toBe("'@SUM(A1:A10)");
    expect(sanitizeForCsvFormulaInjection("normal_text")).toBe("normal_text");
  });

  it("should correctly escape cells per RFC 4180", () => {
    expect(escapeCsvCell(null)).toBe("");
    expect(escapeCsvCell(undefined)).toBe("");
    expect(escapeCsvCell(0)).toBe("0");
    expect(escapeCsvCell("simple")).toBe("simple");
    expect(escapeCsvCell('text with "quotes"')).toBe('"text with ""quotes"""');
    expect(escapeCsvCell("text, with comma")).toBe('"text, with comma"');
  });

  it("should compute deterministic SHA-256 digests via Web Crypto API", async () => {
    const sample = "Sushi AI Scientific Integrity 2026";
    const hash = await computeSha256(sample);

    expect(hash).toHaveLength(64);
    expect(hash).toMatch(/^[a-f0-9]{64}$/);

    // Determinism test
    const hash2 = await computeSha256(sample);
    expect(hash).toBe(hash2);
  });

  it("should generate valid export IDs with timestamp prefix", () => {
    const id = generateExportId();
    expect(id).toMatch(/^EXP-\d{14}-[A-Z0-9]{4}$/);
  });

  it("should build strongly typed experiment manifest with verified YOLOv8n identity & SHA-256", () => {
    const manifest = buildExperimentManifest({
      exportId: "EXP-20261119120000-TEST",
      timestamp: "2026-11-19T12:00:00.000Z",
      inference: mockInference,
      inputImageFilename: "plate0344.jpg",
      checksums: {
        input_image_sha256: "a".repeat(64),
        json_export_sha256: "b".repeat(64),
        csv_export_sha256: "c".repeat(64),
        annotated_png_sha256: "d".repeat(64),
      },
    });

    expect(manifest.export_id).toBe("EXP-20261119120000-TEST");
    expect(manifest.scientific_metadata.target_journal).toBe("JOUTICA");
    expect(manifest.scientific_metadata.model_id).toBe("E11_B_hard_negative_200");
    expect(manifest.scientific_metadata.model_architecture).toBe("YOLOv8n E11-B Unified 21-Class (Hard Negative Remediation)");
    expect(manifest.scientific_metadata.checkpoint_sha256).toBe("95758a87106d2af633431b7e77e83540dc1d5c1849d4d013432f74ca80894583");
    expect(manifest.scientific_metadata.nutrition_provenance_summary?.shari).toContain("USDA FDC 168930");
    expect(manifest.scientific_metadata.nutrition_provenance_summary?.nori).toContain("MEXT Item 09004");
    expect(manifest.scientific_metadata.nutrition_provenance_summary?.sauce).toContain("USDA FDC 171009");
    expect(manifest.scientific_metadata.erratum_5f_reference).toContain("114.0g");
    expect(manifest.scientific_metadata.erratum_5f_reference).toContain("122.0g");
    expect(manifest.checksums.input_image_sha256).toBe("a".repeat(64));
  });

  it("should bundle complete research export from an inference snapshot", async () => {
    const mockImageBlob = new Blob(["mock-image-data-binary"], { type: "image/jpeg" });

    const bundle = await bundleExperimentExport({
      inference: mockInference,
      inputImageBlob: mockImageBlob,
      inputImageFilename: "sushi_plate.jpg",
    });

    expect(bundle.exportId).toBeDefined();
    expect(bundle.jsonText).toContain("sushi_ai_research_v1");
    expect(bundle.jsonText).toContain("YOLOv8n");
    expect(bundle.csvText).toContain(CSV_RESEARCH_HEADERS[0]);
    expect(bundle.checksums.input_image_sha256).toHaveLength(64);
    expect(bundle.checksums.json_export_sha256).toHaveLength(64);
    expect(bundle.checksums.csv_export_sha256).toHaveLength(64);
    expect(bundle.checksums.annotated_png_sha256).toHaveLength(64);
    expect(bundle.manifest.export_id).toBe(bundle.exportId);
  });
});
