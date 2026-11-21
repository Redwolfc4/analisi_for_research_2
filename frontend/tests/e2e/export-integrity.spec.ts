import { test, expect } from "@playwright/test";
import { TEST_IMAGES, readDownloadArtifact, calculateSha256 } from "./fixtures";
import fs from "fs";
import path from "path";

test.describe("Sushi AI Studio - Scientific Export Integrity & Golden Plate 0344 (Scenarios 19 - 20)", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/dashboard");
    await page.waitForLoadState("domcontentloaded");
  });

  // =========================================================================
  // SCENARIO 19 & 20: [REAL] Export Dialog & Four-File Bundle Download with Independent Hash Verification
  // =========================================================================
  test("[REAL] E2E_19_20: Ekspor Artefak Riset Ilmiah & Verifikasi Independen Hash SHA-256", async ({
    page,
  }) => {
    test.setTimeout(90000);

    // 1. Upload Golden Plate 0344 and run inference
    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);
    await page.getByRole("button", { name: "Analisis Gambar" }).click();

    await expect(page.locator("text=Ringkasan Estimasi Piring (Plate Summary)")).toBeVisible({
      timeout: 30000,
    });

    // 2. Open Export Dialog
    const exportBtn = page.getByRole("button", { name: "Ekspor Riset (JOUTICA)" });
    await expect(exportBtn).toBeVisible();
    await exportBtn.click();

    // 3. Verify Export Dialog is open
    const dialogTitle = page.locator("text=Ekspor Artefak Penelitian Sushi AI");
    await expect(dialogTitle).toBeVisible();

    // Wait until hash computation finishes and action buttons appear
    const downloadJsonBtn = page.getByRole("button", { name: "Unduh JSON Riset" });
    await expect(downloadJsonBtn).toBeVisible({ timeout: 15000 });

    const downloadCsvBtn = page.getByRole("button", { name: "Unduh CSV Deteksi" });
    const downloadPngBtn = page.getByRole("button", { name: "Unduh PNG Anotasi Asli" });
    const downloadManifestBtn = page.getByRole("button", { name: "Unduh Manifest JSON" });

    // Temporary download target directory
    const downloadDir = path.resolve(__dirname, "../../test-results/downloads");
    await fs.promises.mkdir(downloadDir, { recursive: true });

    // 4. Download JSON
    const jsonDownloadPromise = page.waitForEvent("download");
    await downloadJsonBtn.click();
    const jsonDownload = await jsonDownloadPromise;
    const jsonPath = path.join(downloadDir, jsonDownload.suggestedFilename());
    await jsonDownload.saveAs(jsonPath);

    // 5. Download CSV
    const csvDownloadPromise = page.waitForEvent("download");
    await downloadCsvBtn.click();
    const csvDownload = await csvDownloadPromise;
    const csvPath = path.join(downloadDir, csvDownload.suggestedFilename());
    await csvDownload.saveAs(csvPath);

    // 6. Download PNG
    const pngDownloadPromise = page.waitForEvent("download");
    await downloadPngBtn.click();
    const pngDownload = await pngDownloadPromise;
    const pngPath = path.join(downloadDir, pngDownload.suggestedFilename());
    await pngDownload.saveAs(pngPath);

    // 7. Download Manifest
    const manifestDownloadPromise = page.waitForEvent("download");
    await downloadManifestBtn.click();
    const manifestDownload = await manifestDownloadPromise;
    const manifestPath = path.join(downloadDir, manifestDownload.suggestedFilename());
    await manifestDownload.saveAs(manifestPath);

    // =========================================================================
    // SECTION E: FILE-BASED SCIENTIFIC DATA INTEGRITY VERIFICATION
    // =========================================================================
    // Read raw downloaded bytes from disk
    const jsonContent = await fs.promises.readFile(jsonPath, "utf-8");
    const csvContent = await fs.promises.readFile(csvPath, "utf-8");
    const pngBuffer = await fs.promises.readFile(pngPath);
    const manifestContent = await fs.promises.readFile(manifestPath, "utf-8");

    // Independently calculate SHA-256 from downloaded bytes
    const computedJsonHash = calculateSha256(jsonContent);
    const computedCsvHash = calculateSha256(csvContent);
    const computedPngHash = calculateSha256(pngBuffer);

    // Parse Manifest
    const manifest = JSON.parse(manifestContent);
    expect(manifest.manifest_version).toBe("1.0.0");
    expect(manifest.scientific_metadata.target_journal).toBe("JOUTICA");
    expect(manifest.scientific_metadata.model_architecture).toBe("YOLOv8n (E2 Stage 2 Private11)");
    expect(manifest.scientific_metadata.checkpoint_sha256).toBe(
      "43194cb25873d281f523b58ebb3d9c9d419f9d706e81d3dc9938f2f1124ef694"
    );

    // CRITICAL QUALITY GATE: Compare computed hashes against manifest checksums
    expect(computedJsonHash).toBe(manifest.checksums.json_export_sha256);
    expect(computedCsvHash).toBe(manifest.checksums.csv_export_sha256);
    expect(computedPngHash).toBe(manifest.checksums.annotated_png_sha256);

    // =========================================================================
    // VERIFY CSV RESEARCH TABLE (RFC 4180, 31 Columns, Anti-DDE, Null Preservation)
    // =========================================================================
    const csvLines = csvContent.trim().split("\n");
    const headers = csvLines[0].split(",");
    expect(headers.length).toBe(31);

    // Mandatory columns
    expect(headers).toContain("detection_id");
    expect(headers).toContain("detected_class");
    expect(headers).toContain("shari_ref_id");
    expect(headers).toContain("topping_ref_id");
    expect(headers).toContain("nori_ref_id");
    expect(headers).toContain("sauce_ref_id");
    expect(headers).toContain("actual_weight_g");
    expect(headers).toContain("excluded_from_total");

    // Row count: 1 header + 7 detections = 8 lines
    expect(csvLines.length).toBe(8);

    // Null preservation check: actual_weight_g must be empty "" not "0" or "null"
    const actualWeightIdx = headers.indexOf("actual_weight_g");
    for (let i = 1; i < csvLines.length; i++) {
      const cols = csvLines[i].split(",");
      expect(cols[actualWeightIdx]).toBe("");
    }

    // =========================================================================
    // VERIFY JSON RESEARCH EXPORT
    // =========================================================================
    const jsonParsed = JSON.parse(jsonContent);
    const summary = jsonParsed.inference.summary;
    expect(summary.total_pieces_detected).toBe(7);
    expect(summary.total_estimated_weight_g).toBe(194.0);
    expect(summary.total_estimated_kcal).toBe(274.89);
    expect(summary.empirical_validation_status).toBe(
      "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH"
    );

    // Privacy Sanitization: ensure no local host paths in JSON or Manifest
    expect(jsonContent).not.toContain("/run/media/salahudin");
    expect(manifestContent).not.toContain("/run/media/salahudin");
    expect(jsonContent).not.toContain("/home/salahudin");
    expect(manifestContent).not.toContain("/home/salahudin");

    // Close Dialog
    const closeBtn = page.locator("button:has-text('✕'), button:has(svg.lucide-x)").first();
    await closeBtn.click();
    await expect(dialogTitle).not.toBeVisible();
  });
});
