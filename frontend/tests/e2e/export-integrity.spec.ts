import { test, expect } from "@playwright/test";
import fs from "fs";
import { calculateSha256 } from "./fixtures";
import { PLATE_0344, openAnalysis, uploadAndWait } from "./helpers";

test("[REAL] 19-20 the four export files match the manifest checksums and the plate result", async ({ page }, testInfo) => {
  test.setTimeout(90000);
  await openAnalysis(page);
  await uploadAndWait(page);
  await page.getByRole("button", { name: "Export results" }).click();
  await expect(page.getByRole("button", { name: "Download JSON" })).toBeVisible({ timeout: 15000 });

  const save = async (button: string) => {
    const waiting = page.waitForEvent("download");
    await page.getByRole("button", { name: button, exact: true }).click();
    const download = await waiting;
    const target = testInfo.outputPath(download.suggestedFilename());
    await download.saveAs(target);
    return fs.promises.readFile(target);
  };
  const json = await save("Download JSON");
  const csv = await save("Download CSV");
  const png = await save("Download annotated PNG");
  const manifestText = (await save("Download manifest")).toString("utf-8");
  const manifest = JSON.parse(manifestText);

  expect(calculateSha256(json)).toBe(manifest.checksums.json_export_sha256);
  expect(calculateSha256(csv)).toBe(manifest.checksums.csv_export_sha256);
  expect(calculateSha256(png)).toBe(manifest.checksums.annotated_png_sha256);
  expect(manifest.scientific_metadata.model_id).toBe("E12_gunkan_unified");
  expect(manifest.scientific_metadata.provenance_schema).toContain("recipe_energy_reference_v5.csv");

  const lines = csv.toString("utf-8").trim().split("\n");
  const headers = lines[0].trim().split(",");
  expect(headers).toHaveLength(32);
  for (const name of ["detected_class", "topping_ref_id", "nori_ref_id", "actual_weight_g", "energy_scope"]) {
    expect(headers).toContain(name);
  }
  expect(lines).toHaveLength(PLATE_0344.pieces + 1);
  expect(lines.filter((l) => l.includes("BASE_WITHOUT_TOPPING"))).toHaveLength(PLATE_0344.gunkan);

  const summary = JSON.parse(json.toString("utf-8")).inference.summary;
  expect(summary.total_pieces_detected).toBe(PLATE_0344.pieces);
  expect(summary.total_estimated_weight_g).toBe(Number(PLATE_0344.weight));
  expect(summary.total_estimated_kcal).toBe(Number(PLATE_0344.kcal));

  for (const text of [json.toString("utf-8"), manifestText]) {
    expect(text).not.toMatch(/\/(run\/media|home)\//);
  }
});
