import { describe, it, expect } from "vitest";
import {
  CANONICAL_CLASSES,
  getClassColor,
  getClassHexColor,
  getClassVisualConfig,
} from "@/constants/classes";
import {
  MAX_FILE_SIZE_BYTES,
  MAX_FILE_SIZE_MB,
  ALLOWED_IMAGE_EXTENSIONS,
  isAllowedImageExtension,
} from "@/constants/limits";
import {
  DEFAULT_ANALYSIS_PARAMETERS,
  PARAMETER_BOUNDS,
} from "@/constants/parameters";
import {
  formatKcal,
  formatGrams,
  formatPercent,
  formatMs,
} from "@/lib/utils/formatters";
import {
  GOLDEN_PLATE_METADATA,
  GOLDEN_PLATE_DETECTIONS,
} from "@/data/goldenPlateSample";
import {
  SUSHI_RECIPES,
} from "@/data/sushiRecipes";

describe("Reusable Architecture & Centralized Constants Suite", () => {
  describe("Canonical Classes & Visual Tokens", () => {
    it("should provide visual configs for the 18 model classes", () => {
      const canonicalNames = SUSHI_RECIPES.map((r) => r.canonicalClass);
      expect(Object.keys(CANONICAL_CLASSES).sort()).toEqual([...canonicalNames].sort());

      for (const name of canonicalNames) {
        expect(CANONICAL_CLASSES[name]).toBeDefined();
        const cfg = getClassVisualConfig(name);
        expect(cfg.canonicalName).toBe(name);
        expect(cfg.hexColor).toMatch(/^#[0-9a-fA-F]{6}$/);
        expect(cfg.tailwind.border).toBeTruthy();
        expect(cfg.tailwind.bg).toBeTruthy();
        expect(cfg.tailwind.text).toBeTruthy();
      }
    });

    it("should safely fall back for unknown class names", () => {
      const unknownCfg = getClassVisualConfig("non_existent_sushi_class");
      expect(unknownCfg.id).toBe(-1);
      expect(unknownCfg.hexColor).toBe("#38bdf8");
      expect(getClassHexColor("non_existent_sushi_class")).toBe("#38bdf8");
      expect(getClassColor("non_existent_sushi_class").border).toBe("border-sky-400");
    });
  });

  describe("File Limits & Parameter Guards", () => {
    it("should validate file size limits and extensions", () => {
      expect(MAX_FILE_SIZE_BYTES).toBe(10 * 1024 * 1024);
      expect(MAX_FILE_SIZE_MB).toBe(10);
      expect(ALLOWED_IMAGE_EXTENSIONS).toContain("jpg");
      expect(ALLOWED_IMAGE_EXTENSIONS).toContain("png");
      expect(isAllowedImageExtension("sushi.jpg")).toBe(true);
      expect(isAllowedImageExtension("sushi.PNG")).toBe(true);
      expect(isAllowedImageExtension("sushi.exe")).toBe(false);
    });

    it("should enforce parameter default constraints and bounds", () => {
      expect(DEFAULT_ANALYSIS_PARAMETERS.confThresh).toBe(0.30);
      expect(DEFAULT_ANALYSIS_PARAMETERS.iouThresh).toBe(0.55);
      expect(DEFAULT_ANALYSIS_PARAMETERS.containmentThresh).toBe(0.4);
      expect(DEFAULT_ANALYSIS_PARAMETERS.baselineMethod).toBe("B2");

      expect(PARAMETER_BOUNDS.confThresh.min).toBe(0.01);
      expect(PARAMETER_BOUNDS.confThresh.max).toBe(0.95);
      expect(PARAMETER_BOUNDS.iouThresh.min).toBe(0.05);
      expect(PARAMETER_BOUNDS.iouThresh.max).toBe(0.95);
    });
  });

  describe("Pure Utility Formatters", () => {
    it("should format nutrition and benchmark metrics deterministically", () => {
      expect(formatKcal(274.89)).toBe("274.89 kcal");
      expect(formatGrams(194.0)).toBe("194.0 g");
      expect(formatPercent(0.9628)).toBe("96%");
      expect(formatMs(6.94)).toBe("6.9 ms");
    });

    it("should handle null and undefined values safely", () => {
      expect(formatKcal(null)).toBe("—");
      expect(formatGrams(undefined)).toBe("—");
      expect(formatPercent(NaN)).toBe("—");
      expect(formatMs(null)).toBe("—");
    });
  });

  describe("Golden Plate & Recipe Static Data Integrity", () => {
    it("should maintain Golden Plate #0344 benchmark values", () => {
      expect(GOLDEN_PLATE_METADATA.plateId).toBe("#0344");
      expect(GOLDEN_PLATE_METADATA.totalPieces).toBe(8);
      expect(GOLDEN_PLATE_METADATA.referenceWeightG).toBe(188.0);
      expect(GOLDEN_PLATE_METADATA.estimatedKcalB2).toBe(255.23);
      expect(GOLDEN_PLATE_DETECTIONS).toHaveLength(8);
    });

    it("should contain 18 recipes with one class for every gunkan", () => {
      expect(SUSHI_RECIPES).toHaveLength(18);
      const gunkan = SUSHI_RECIPES.filter((r) => r.category === "Gunkan");
      expect(gunkan.map((r) => r.canonicalClass)).toEqual(["gunkan_nori"]);
      expect(gunkan[0].energyScope).toBe("BASE_WITHOUT_TOPPING");
      expect(gunkan[0].b2Kcal).toBe(33.61);
    });

    it("should have component weights that add up to the total", () => {
      for (const r of SUSHI_RECIPES) {
        const sum = r.shariWeightG + r.toppingWeightG + r.noriWeightG + (r.sauceWeightG ?? 0);
        expect(sum).toBeCloseTo(r.totalWeightG);
      }
    });
  });
});
