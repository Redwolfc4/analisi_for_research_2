import { expect, type Page } from "@playwright/test";
import { TEST_IMAGES } from "./fixtures";

/** Values the active detector (E12_gunkan_unified, seed 42) returns for plate 0344 at the default thresholds. */
export const PLATE_0344 = { pieces: 8, weight: "188.0", kcal: "255.23", kappaMaki: 3, gunkan: 3 };

/** The studio opens on the dashboard tab when it has no photo; the upload field sits on the analysis tab. */
export async function openAnalysis(page: Page) {
  await page.goto("/dashboard");
  await page.waitForLoadState("networkidle");
  if (!(await page.locator("input[type='file']").count())) {
    await page.getByRole("button", { name: /^Analysis/ }).first().click();
  }
}

/** The analysis starts as soon as a photo is chosen. */
export async function uploadAndWait(page: Page, file: string = TEST_IMAGES.GOLDEN_0344) {
  await page.locator("input[type='file']").setInputFiles(file);
  await expect(page.getByText("Plate summary")).toBeVisible({ timeout: 30000 });
}

export const boxes = (page: Page, cls = "") => page.locator(`div[role='button'][aria-label^='Detection ${cls}']`);
