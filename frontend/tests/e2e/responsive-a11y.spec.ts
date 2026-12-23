import { test, expect, type Page } from "@playwright/test";
import { openAnalysis, uploadAndWait } from "./helpers";

const overflows = (page: Page) => page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);

for (const [name, width, height] of [["mobile", 375, 812], ["tablet", 768, 1024], ["desktop", 1440, 900]] as const) {
  test(`${name} (${width} px): no horizontal scrollbar before or after an analysis`, async ({ page }) => {
    await page.setViewportSize({ width, height });
    await page.goto("/dashboard");
    expect(await overflows(page)).toBe(false);
    await openAnalysis(page);
    await uploadAndWait(page);
    expect(await overflows(page)).toBe(false);
    await expect(page.locator("img[alt='Sushi inference preview']")).toBeVisible();
  });
}

test("the detection table and the export dialog work with the keyboard", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await openAnalysis(page);
  await uploadAndWait(page);
  const row = page.locator("div[role='button'][aria-label^='Select detection #1 ']");
  await row.focus();
  await page.keyboard.press("Enter");
  await expect(row).toHaveClass(/ring-1/);

  await page.getByRole("button", { name: "Export results" }).click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).not.toBeVisible();
});
