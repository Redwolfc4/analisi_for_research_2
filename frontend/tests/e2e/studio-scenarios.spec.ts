import { test, expect } from "@playwright/test";
import { TEST_IMAGES } from "./fixtures";
import { PLATE_0344, boxes, openAnalysis, uploadAndWait } from "./helpers";

test.describe("Studio scenarios", () => {
  test.beforeEach(async ({ page }) => {
    await openAnalysis(page);
  });

  test("[REAL] 01 the studio opens with the backend online and the active model", async ({ page }) => {
    await expect(page.getByText("No photo loaded yet")).toBeVisible();
    await expect(page.locator("header").first()).toContainText("ONLINE");
    await expect(page.getByText("E12_gunkan_unified").first()).toBeVisible();
  });

  test("[REAL] 02 a JPG is previewed and Reset becomes available", async ({ page }) => {
    await uploadAndWait(page);
    await expect(page.locator("img[alt='Sushi inference preview']")).toBeVisible();
    await expect(page.getByRole("button", { name: "Reset" })).toBeEnabled();
  });

  test("[REAL] 03 a PNG is accepted", async ({ page }) => {
    await uploadAndWait(page, TEST_IMAGES.VALID_PNG);
    await expect(page.locator("img[alt='Sushi inference preview']")).toBeVisible();
  });

  test("[INT] 04 a PDF is rejected", async ({ page }) => {
    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.INVALID_PDF);
    await expect(page.getByText("Unsupported file format")).toBeVisible();
    await expect(page.getByText("No photo loaded yet")).toBeVisible();
  });

  test("[MOCK] 05 a file over the size limit is rejected", async ({ page }) => {
    await page.evaluate(() => {
      const input = document.querySelector("input[type='file']") as HTMLInputElement;
      const dt = new DataTransfer();
      dt.items.add(new File([new Uint8Array(16 * 1024 * 1024)], "large.jpg", { type: "image/jpeg" }));
      input.files = dt.files;
      input.dispatchEvent(new Event("change", { bubbles: true }));
    });
    await expect(page.getByText("exceeds the limit of 10 MB")).toBeVisible();
  });

  test("[REAL] 07 plate 0344 gives the expected pieces, weight and energy", async ({ page }) => {
    await uploadAndWait(page);
    await expect(boxes(page)).toHaveCount(PLATE_0344.pieces);
    await expect(page.getByText(`${PLATE_0344.weight}g`).first()).toBeVisible();
    await expect(page.getByText(`${PLATE_0344.kcal}kcal`).first()).toBeVisible();
    await expect(page.getByText("The portion weights are assumptions and were not weighed.")).toBeVisible();
  });

  test("[REAL] 08 the gunkan energy is labelled as base energy without topping", async ({ page }) => {
    await uploadAndWait(page);
    await expect(boxes(page, "gunkan_nori")).toHaveCount(PLATE_0344.gunkan);
    await expect(page.getByText("Base energy (rice and nori). Topping not included.").first()).toBeVisible();
    await expect(
      page.getByText("The energy of gunkan_nori covers the rice and nori base only. The topping is not included.")
    ).toBeVisible();
  });

  test("[REAL] 09 every box lies on the photo at the coordinates of the API", async ({ page }) => {
    const reply = page.waitForResponse("**/api/v1/inference/analyze");
    await uploadAndWait(page);
    const { detections } = await (await reply).json();
    const img = (await page.locator("img[alt='Sushi inference preview']").boundingBox())!;
    for (const det of detections) {
      const box = (await page.locator(`div[role='button'][aria-label='Detection ${det.detected_class} #${det.detection_id}']`).boundingBox())!;
      expect(Math.abs(((box.x - img.x) / img.width) * 640 - det.bbox[0])).toBeLessThan(2);
      expect(Math.abs(((box.y - img.y) / img.height) * 640 - det.bbox[1])).toBeLessThan(2);
    }
  });

  test("[REAL] 12 a higher confidence threshold removes the weakest box", async ({ page }) => {
    await page.getByRole("button", { name: /^Settings/ }).first().click();
    await page.locator("input[type='range']").first().fill("0.5");
    await page.getByRole("button", { name: /^Analysis/ }).first().click();
    await uploadAndWait(page);
    await expect(boxes(page)).toHaveCount(PLATE_0344.pieces - 1);
  });

  test("[REAL] 13 the table and the photo highlight the same piece, and the filter works", async ({ page }) => {
    await uploadAndWait(page);
    const row = page.locator("div[role='button'][aria-label^='Select detection #1 ']");
    await row.hover();
    await expect(page.locator("div[role='button'][aria-label^='Detection '][aria-label$='#1']")).toHaveClass(/ring-2/);

    const filter = page.getByLabel("Filter by sushi class");
    await filter.selectOption("kappa_maki");
    await expect(boxes(page)).toHaveCount(PLATE_0344.kappaMaki);
    await filter.selectOption("ALL");
    await expect(boxes(page)).toHaveCount(PLATE_0344.pieces);
  });

  test("[REAL] 16 a photo without sushi gives zero pieces", async ({ page }) => {
    await uploadAndWait(page, TEST_IMAGES.EMPTY_NEGATIVE);
    await expect(boxes(page)).toHaveCount(0);
    await expect(page.getByText("0pcs").first()).toBeVisible();
  });

  test("[MOCK] 17 a backend error is shown with a retry button", async ({ page }) => {
    await page.route("**/api/v1/inference/analyze", (route) =>
      route.fulfill({
        status: 500,
        contentType: "application/json",
        body: JSON.stringify({ detail: "Simulated backend error" }),
      })
    );
    await page.locator("input[type='file']").setInputFiles(TEST_IMAGES.GOLDEN_0344);
    await expect(page.getByText("The analysis failed")).toBeVisible();
    await expect(page.getByText("Simulated backend error")).toBeVisible();
    await expect(page.getByRole("button", { name: "Try again" })).toBeVisible();
  });

  test("[REAL] 18 Reset clears the photo and the result", async ({ page }) => {
    await uploadAndWait(page);
    await page.getByRole("button", { name: "Reset" }).click();
    await expect(page.getByText("No photo loaded yet")).toBeVisible();
    await expect(page.getByText("No analysis yet")).toBeVisible();
  });
});
