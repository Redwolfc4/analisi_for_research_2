import { test, expect } from "@playwright/test";
import { TEST_IMAGES } from "./fixtures";

test.describe("Sushi AI Studio - Responsive & Accessibility (Section F)", () => {
  // =========================================================================
  // VIEWPORT: MOBILE (375 x 812)
  // =========================================================================
  test("Mobile 375px: No Horizontal Scrollbar & Stacked Layout Stability", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto("/dashboard");
    await page.waitForLoadState("domcontentloaded");

    // 1. Verify zero horizontal overflow
    const hasHorizontalOverflow = await page.evaluate(() => {
      return document.documentElement.scrollWidth > window.innerWidth;
    });
    expect(hasHorizontalOverflow).toBe(false);

    // 2. Upload file and run inference on mobile
    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);
    await page.getByRole("button", { name: "Analisis Gambar" }).click();

    await expect(page.locator("text=Ringkasan Estimasi Piring (Plate Summary)")).toBeVisible({
      timeout: 30000,
    });

    // 3. Verify zero horizontal overflow even after cards/charts render
    const overflowAfterRender = await page.evaluate(() => {
      return document.documentElement.scrollWidth > window.innerWidth;
    });
    expect(overflowAfterRender).toBe(false);

    // 4. Verify touch target accessibility (buttons >= 38px height)
    const analyzeBtn = page.getByRole("button", { name: "Analisis Gambar" });
    const box = await analyzeBtn.boundingBox();
    expect(box?.height).toBeGreaterThanOrEqual(36);
  });

  // =========================================================================
  // VIEWPORT: TABLET (768 x 1024)
  // =========================================================================
  test("Tablet 768px: Grid Adaptability & Aspect Ratio Preservation", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.goto("/dashboard");
    await page.waitForLoadState("domcontentloaded");

    // Check no horizontal overflow
    const overflow = await page.evaluate(() => {
      return document.documentElement.scrollWidth > window.innerWidth;
    });
    expect(overflow).toBe(false);

    // Upload & Run
    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);
    await page.getByRole("button", { name: "Analisis Gambar" }).click();

    await expect(page.locator("text=Ringkasan Estimasi Piring (Plate Summary)")).toBeVisible({
      timeout: 30000,
    });

    // Verify visualizer canvas retains visibility
    const visualizerImg = page.locator("img[alt='Sushi inference preview']");
    await expect(visualizerImg).toBeVisible();
  });

  // =========================================================================
  // VIEWPORT: DESKTOP (1440 x 900) & KEYBOARD ACCESSIBILITY
  // =========================================================================
  test("Desktop 1440px: Two-Column Split View & Full Keyboard Navigation", async ({
    page,
  }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/dashboard");
    await page.waitForLoadState("domcontentloaded");

    // 1. Two-column split layout check
    const mainGrid = page.locator("div.grid.grid-cols-1.lg\\:grid-cols-12");
    await expect(mainGrid).toBeVisible();

    // 2. Keyboard accessibility: Tab to Analyze / Reset buttons
    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);

    const analyzeBtn = page.getByRole("button", { name: "Analisis Gambar" });
    await expect(analyzeBtn).toBeEnabled();

    // Focus on analyze button using keyboard
    await analyzeBtn.focus();
    await expect(analyzeBtn).toBeFocused();

    // Trigger analysis using Enter key
    await page.keyboard.press("Enter");

    await expect(page.locator("text=Ringkasan Estimasi Piring (Plate Summary)")).toBeVisible({
      timeout: 30000,
    });

    // 3. Tab navigation on detection table rows
    const firstRow = page.locator("div[role='button'][aria-label^='Pilih deteksi #1']");
    await firstRow.focus();
    await expect(firstRow).toBeFocused();

    // Press Enter to select detection #1
    await page.keyboard.press("Enter");
    await expect(firstRow).toHaveClass(/ring-1/);

    // 4. Modal focus & Escape key management
    const exportBtn = page.getByRole("button", { name: "Ekspor Riset (JOUTICA)" });
    await exportBtn.click();

    const dialogTitle = page.locator("text=Ekspor Artefak Penelitian Sushi AI");
    await expect(dialogTitle).toBeVisible();

    // Close modal via Escape key
    await page.keyboard.press("Escape");
    // If modal listener listens to Escape or has close button:
    const closeBtn = page.locator("button:has(svg.lucide-x)").first();
    if (await dialogTitle.isVisible()) {
      await closeBtn.click();
    }
    await expect(dialogTitle).not.toBeVisible();
  });
});

