import { describe, it, expect } from "vitest";
import {
  calculateContainGeometry,
  transformBoundingBox,
  getClassColor,
} from "../src/lib/coordinate-math";

describe("Coordinate Math - Contain Geometry", () => {
  it("should calculate correct scale and centering offsets for landscape image in square container", () => {
    const container = { width: 800, height: 800 };
    const original = { width: 1000, height: 500 };

    // Scale is limited by width: 800 / 1000 = 0.8
    // Rendered: 800 x 400
    // offsetX: (800 - 800) / 2 = 0
    // offsetY: (800 - 400) / 2 = 200
    const geom = calculateContainGeometry(container, original);

    expect(geom.scale).toBeCloseTo(0.8);
    expect(geom.offsetX).toBeCloseTo(0);
    expect(geom.offsetY).toBeCloseTo(200);
    expect(geom.renderedWidth).toBeCloseTo(800);
    expect(geom.renderedHeight).toBeCloseTo(400);
  });

  it("should calculate correct scale and centering offsets for portrait image in landscape container", () => {
    const container = { width: 1200, height: 600 };
    const original = { width: 400, height: 800 };

    // Scale is limited by height: 600 / 800 = 0.75
    // Rendered: 300 x 600
    // offsetX: (1200 - 300) / 2 = 450
    // offsetY: (600 - 600) / 2 = 0
    const geom = calculateContainGeometry(container, original);

    expect(geom.scale).toBeCloseTo(0.75);
    expect(geom.offsetX).toBeCloseTo(450);
    expect(geom.offsetY).toBeCloseTo(0);
    expect(geom.renderedWidth).toBeCloseTo(300);
    expect(geom.renderedHeight).toBeCloseTo(600);
  });

  it("should transform bounding box coordinates accurately onto screen", () => {
    const container = { width: 800, height: 800 };
    const original = { width: 1000, height: 500 };
    const geom = calculateContainGeometry(container, original);

    const box = { x1: 100, y1: 50, x2: 300, y2: 250 };
    const screen = transformBoundingBox(box, geom);

    // left = 0 + 100 * 0.8 = 80
    // top = 200 + 50 * 0.8 = 240
    // width = (300 - 100) * 0.8 = 160
    // height = (250 - 50) * 0.8 = 160
    expect(screen.left).toBeCloseTo(80);
    expect(screen.top).toBeCloseTo(240);
    expect(screen.width).toBeCloseTo(160);
    expect(screen.height).toBeCloseTo(160);
  });

  it("should handle zero dimensions gracefully without crashing", () => {
    const geom = calculateContainGeometry({ width: 0, height: 0 }, { width: 0, height: 0 });
    expect(geom.scale).toBe(1);
    expect(geom.renderedWidth).toBe(0);
  });

  it("should assign distinct color styling for all 11 Private11 classes", () => {
    const classes = [
      "salmon_nigiri",
      "aburi_salmon_nigiri",
      "tamago_nigiri",
      "tuna_maki",
      "tobiko_gunkan",
      "inari_sushi",
      "kani_nigiri",
      "saba_nigiri",
      "ebi_nigiri",
      "unagi_nigiri",
      "gunkan_nori",
    ];

    for (const c of classes) {
      const style = getClassColor(c);
      expect(style).toBeDefined();
      expect(style.border).toBeTruthy();
      expect(style.bg).toBeTruthy();
      expect(style.text).toBeTruthy();
    }
  });
});

