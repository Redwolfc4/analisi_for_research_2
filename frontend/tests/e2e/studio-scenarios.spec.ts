import { test, expect } from "@playwright/test";
import { TEST_IMAGES } from "./fixtures";

test.describe("Sushi AI Studio - Functional E2E Scenarios (Scenarios 1 - 18)", () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to studio workspace
    await page.goto("/dashboard");
    await page.waitForLoadState("domcontentloaded");
  });

  // =========================================================================
  // SCENARIO 01: [REAL] Studio Loads Successfully
  // =========================================================================
  test("[REAL] E2E_01: Membuka Sushi AI Studio - Header, Banner, Dropzone, and Status Online", async ({
    page,
  }) => {
    // Header elements
    await expect(page.locator("h1")).toContainText("Sushi AI");
    await expect(page.locator("header")).toContainText("YOLOv8n E2 Stage 2");

    // Scientific banner notice
    await expect(page.locator("text=RECIPE_DERIVED_PROXY").first()).toBeVisible();

    // Initial placeholder when no image loaded
    await expect(
      page.locator("text=Belum ada gambar sushi yang dimuat")
    ).toBeVisible();

    // Backend status check
    const headerEl = page.locator("header");
    await expect(headerEl).toContainText("FastAPI:");
    await expect(headerEl).toContainText("ONLINE");
  });

  // =========================================================================
  // SCENARIO 02 & 06: [INT] Valid JPG Upload & Image Preview Rendering
  // =========================================================================
  test("[INT] E2E_02_06: Upload Berkas Citra JPG Valid & Menampilkan Preview", async ({
    page,
  }) => {
    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);

    // Preview image should be rendered
    const previewImg = page.locator("img[alt='Sushi inference preview']");
    await expect(previewImg).toBeVisible({ timeout: 10000 });

    // Analyze button must become enabled
    const analyzeBtn = page.getByRole("button", { name: "Analisis Gambar" });
    await expect(analyzeBtn).toBeEnabled();

    // Reset button becomes enabled
    const resetBtn = page.getByRole("button", { name: "Reset" });
    await expect(resetBtn).toBeEnabled();
  });

  // =========================================================================
  // SCENARIO 03: [INT] Valid PNG Upload
  // =========================================================================
  test("[INT] E2E_03: Upload Berkas Citra PNG Valid", async ({ page }) => {
    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.VALID_PNG);

    const previewImg = page.locator("img[alt='Sushi inference preview']");
    await expect(previewImg).toBeVisible({ timeout: 10000 });

    const analyzeBtn = page.getByRole("button", { name: "Analisis Gambar" });
    await expect(analyzeBtn).toBeEnabled();
  });

  // =========================================================================
  // SCENARIO 04: [INT] Reject Invalid File Format
  // =========================================================================
  test("[INT] E2E_04: Menolak File Format Tidak Valid (PDF/TXT)", async ({ page }) => {
    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.INVALID_PDF);

    // Validation error text in dropzone
    const errorMsg = page.locator("text=Format file tidak didukung");
    await expect(errorMsg).toBeVisible();

    // Analyze button should remain disabled or reset
    const analyzeBtn = page.getByRole("button", { name: "Analisis Gambar" });
    await expect(analyzeBtn).toBeDisabled();
  });

  // =========================================================================
  // SCENARIO 05: [MOCK] Reject Oversized Files (> 15MB)
  // =========================================================================
  test("[MOCK] E2E_05: Menolak Berkas yang Melebihi Batas Ukuran", async ({ page }) => {
    // Intercept with synthetic large file metadata
    await page.evaluate(() => {
      const dropzoneInput = document.querySelector("input[type='file']") as HTMLInputElement;
      if (dropzoneInput) {
        // Create 16 MB mock file
        const largeBlob = new Blob([new Uint8Array(16 * 1024 * 1024)], { type: "image/jpeg" });
        const largeFile = new File([largeBlob], "oversize_sushi.jpg", { type: "image/jpeg" });
        const dt = new DataTransfer();
        dt.items.add(largeFile);
        dropzoneInput.files = dt.files;
        dropzoneInput.dispatchEvent(new Event("change", { bubbles: true }));
      }
    });

    const errorMsg = page.locator("text=melebihi batas");
    await expect(errorMsg).toBeVisible();
  });

  // =========================================================================
  // SCENARIO 07, 08, 09, 10, 11: [REAL] Real YOLO Inference & BBox Validation
  // =========================================================================
  test("[REAL] E2E_07_11: Eksekusi Inferensi YOLO Asli Piring 0344, Render BBox, & Ringkasan", async ({
    page,
  }) => {
    test.setTimeout(60000);

    // 1. Upload Golden Plate 0344
    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);

    // 2. Click Analyze
    const analyzeBtn = page.getByRole("button", { name: "Analisis Gambar" });
    await expect(analyzeBtn).toBeEnabled();
    await analyzeBtn.click();

    // 3. Wait for inference results to render
    const summaryTitle = page.locator("text=Ringkasan Estimasi Piring (Plate Summary)");
    await expect(summaryTitle).toBeVisible({ timeout: 30000 });

    // 4. Bounding boxes on canvas: 7 active sushi pieces
    const detectionBoxes = page.locator("div[role='button'][aria-label^='Deteksi ']");
    const boxCount = await detectionBoxes.count();
    expect(boxCount).toBe(7);

    // 5. Plate Summary verification
    const piecesMetric = page.locator("div.text-xl:has-text('pcs')");
    await expect(piecesMetric).toContainText("7");
    await expect(page.locator("text=194.0").first()).toBeVisible();
    await expect(page.locator("text=274.89").first()).toBeVisible();

    // 6. Ingredient Breakdown verification
    const ingSection = page.locator("text=Ringkasan Dekonstruksi Bahan Piring (Formula B2)");
    await expect(ingSection).toBeVisible();
    await expect(page.locator("text=114.0g").first()).toBeVisible(); // Shari
    await expect(page.locator("text=148.2 kcal").first()).toBeVisible();

    // 7. Scientific notice: actual_weight_g = null
    await expect(page.locator("text=Fisik: null (Belum Diukur)").first()).toBeVisible();
  });

  // =========================================================================
  // SCENARIO 12: [REAL] Modify Inference Parameters (Threshold Sweep)
  // =========================================================================
  test("[REAL] E2E_12: Modifikasi Parameter Ambang Batas Inferensi", async ({ page }) => {
    test.setTimeout(60000);

    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);
    await page.getByRole("button", { name: "Analisis Gambar" }).click();

    await expect(page.locator("text=Ringkasan Estimasi Piring (Plate Summary)")).toBeVisible({
      timeout: 30000,
    });

    // Locate Confidence Slider
    const confSlider = page.locator("input[type='range']").first();
    await confSlider.fill("0.50");
    await confSlider.dispatchEvent("change");

    // Re-run analysis with higher threshold
    const analyzeBtn = page.getByRole("button", { name: "Analisis Gambar" });
    await analyzeBtn.click();

    // Should complete and still maintain 7 dishes (plateau stability)
    const piecesMetric = page.locator("div.text-xl:has-text('pcs')");
    await expect(piecesMetric).toContainText("7");
    await expect(page.locator("text=274.89").first()).toBeVisible();
  });

  // =========================================================================
  // SCENARIO 13 & 14: [INT] Class Filtering and Bidirectional Highlight
  // =========================================================================
  test("[INT] E2E_13_14: Filter Tampilan Kelas & Sinkronisasi Dua Arah (Highlight)", async ({
    page,
  }) => {
    test.setTimeout(60000);

    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);
    await page.getByRole("button", { name: "Analisis Gambar" }).click();

    await expect(page.locator("text=Ringkasan Estimasi Piring (Plate Summary)")).toBeVisible({
      timeout: 30000,
    });

    // 1. Bidirectional hover highlight: hover on first table row
    const firstRow = page.locator("div[role='button'][aria-label^='Pilih deteksi #1']");
    await expect(firstRow).toBeVisible();
    await firstRow.hover();

    // Box #1 on canvas should gain highlight ring
    const firstBox = page.locator("div[role='button'][aria-label^='Deteksi aburi_salmon_nigiri #1']");
    await expect(firstBox).toHaveClass(/ring-2/);

    // 2. Class Filtering dropdown: filter to kappa_maki
    const classFilter = page.locator("select[aria-label='Filter berdasarkan kelas sushi']");
    await expect(classFilter).toBeVisible();
    await classFilter.selectOption("kappa_maki");

    // Only kappa_maki canvas boxes should remain visible (3 pieces)
    const visibleCanvasBoxes = page.locator("div[role='button'][aria-label^='Deteksi kappa_maki']");
    expect(await visibleCanvasBoxes.count()).toBe(3);

    // Table rows should also show 3 items (total 6 matching elements on page)
    const visibleTableRows = page.locator("div[role='button'][aria-label*='kappa_maki']");
    expect(await visibleTableRows.count()).toBe(6);

    // Reset filter
    await classFilter.selectOption("ALL");
  });

  // =========================================================================
  // SCENARIO 15: [MOCK] Gunkan Nori Component Suppression
  // =========================================================================
  test("[MOCK] E2E_15: Supresi Hierarkis Komponen gunkan_nori (Anti-Double Counting)", async ({
    page,
  }) => {
    // Mock an inference response directly with an overlapping gunkan_nori component
    await page.route("**/api/v1/inference/analyze", (route) => {
      route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          status: "SUCCESS",
          image_metadata: {
            filename: "plate.jpg",
            width: 640,
            height: 640,
            channels: 3,
            inference_time_ms: 15.5,
          },
          parameters: {
            model_checkpoint: "runs/sushi/E2_stage2_private11/weights/best.pt",
            baseline_method: "B2",
            conf_thresh: 0.25,
            iou_thresh: 0.5,
            containment_thresh: 0.4,
          },
          summary: {
            total_pieces_detected: 1,
            total_estimated_weight_g: 35.0,
            total_estimated_kcal: 50.0,
            baseline_method: "B2",
            execution_status: "SUCCESS",
            estimate_type: "RECIPE_DERIVED_PROXY",
            empirical_validation_status: "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH",
            has_unverified_assumptions: true,
            has_missing_references: false,
          },
          baseline_comparison: {
            b0_direct_total_kcal: null,
            b0_coverage_pieces: "1/1",
            b0_status: "COMPLETE_PLATE_COVERAGE",
            b1_composite_total_kcal: 50.0,
            b1_status: "DERIVED_FROM_B2",
            b2_deconstructed_total_kcal: 50.0,
            b2_status: "RECIPE_DERIVED_PROXY",
          },
          detections: [
            {
              detection_id: 1,
              detected_class: "corn_mayo_gunkan",
              class_id: 8,
              detection_confidence: 0.92,
              bbox: [100, 100, 200, 200],
              estimated_quantity: 1,
              reference_weight_g: 35.0,
              actual_weight_g: null,
              estimated_kcal: 50.0,
              contribution_to_total_kcal: 50.0,
              excluded_from_total: false,
              suppression_reason: null,
              components_breakdown: null,
              nutrition_provenance: "USDA FDC",
              weight_provenance: "Culinary Standard",
              validity_status: "STANDALONE_DISH",
            },
            {
              detection_id: 2,
              detected_class: "gunkan_nori",
              class_id: 6,
              detection_confidence: 0.85,
              bbox: [105, 105, 195, 195],
              estimated_quantity: 1,
              reference_weight_g: 2.0,
              actual_weight_g: null,
              estimated_kcal: null,
              contribution_to_total_kcal: 0.0,
              excluded_from_total: true,
              suppression_reason: "SUBSUMED_INTO_GUNKAN_DISH",
              components_breakdown: null,
              nutrition_provenance: "MEXT Japan Item 09004",
              weight_provenance: "Culinary Standard",
              validity_status: "SUBSUMED_COMPONENT",
            },
          ],
          warnings: [],
        }),
      });
    });

    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);
    await page.getByRole("button", { name: "Analisis Gambar" }).click();

    await expect(page.locator("text=Ringkasan Estimasi Piring (Plate Summary)")).toBeVisible({
      timeout: 10000,
    });

    // Suppressed nori badge must be rendered
    const suppressedBadge = page.locator("text=SUBSUMED_INTO_GUNKAN_DISH").first();
    await expect(suppressedBadge).toBeVisible();

    // Canvas visualizer diagnostic count badge should show "1 Disupresi"
    await expect(page.locator("text=1 Disupresi")).toBeVisible();
  });

  // =========================================================================
  // SCENARIO 16: [REAL] Empty / Negative Plate Handling (Zero Detections)
  // =========================================================================
  test("[REAL] E2E_16: Penanganan Citra Tanpa Sushi (Zero-Detection State)", async ({ page }) => {
    test.setTimeout(45000);

    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.EMPTY_NEGATIVE);
    await page.getByRole("button", { name: "Analisis Gambar" }).click();

    // Summary should report 0 pieces detected
    await expect(page.locator("text=Ringkasan Estimasi Piring (Plate Summary)")).toBeVisible({
      timeout: 30000,
    });

    const piecesMetric = page.locator("div.text-xl:has-text('pcs')");
    await expect(piecesMetric).toContainText("0");
    await expect(page.locator("text=0.00").first()).toBeVisible();
  });

  // =========================================================================
  // SCENARIO 17: [MOCK] Backend Offline Error Handling
  // =========================================================================
  test("[MOCK] E2E_17: Penanganan Kesalahan Saat Backend Offline / Network Error", async ({
    page,
  }) => {
    // Intercept analyze endpoint to return 500 error
    await page.route("**/api/v1/inference/analyze", (route) => {
      route.fulfill({
        status: 500,
        contentType: "application/json",
        body: JSON.stringify({ detail: "Simulated Backend Service Disruption" }),
      });
    });

    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);
    await page.getByRole("button", { name: "Analisis Gambar" }).click();

    // Graceful error box must be displayed without crashing UI
    const errorBox = page.locator("text=Gagal Menjalankan Inferensi");
    await expect(errorBox).toBeVisible({ timeout: 10000 });
    await expect(page.locator("text=Simulated Backend Service Disruption")).toBeVisible();
  });

  // =========================================================================
  // SCENARIO 18: [INT] Reset / Re-upload Workflow
  // =========================================================================
  test("[INT] E2E_18: Mengatur Ulang Halaman Analisis (Reset)", async ({ page }) => {
    test.setTimeout(45000);

    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);
    await page.getByRole("button", { name: "Analisis Gambar" }).click();

    await expect(page.locator("text=Ringkasan Estimasi Piring (Plate Summary)")).toBeVisible({
      timeout: 30000,
    });

    // Click Reset
    const resetBtn = page.getByRole("button", { name: "Reset" });
    await resetBtn.click();

    // Visualizer should return to placeholder state
    await expect(
      page.locator("text=Belum ada gambar sushi yang dimuat")
    ).toBeVisible();

    // Right column returns to waiting state
    await expect(page.locator("text=Menunggu Eksekusi Inferensi")).toBeVisible();
  });
});
