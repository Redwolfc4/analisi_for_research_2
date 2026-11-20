/**
 * Sushi AI - Research Canvas Annotator
 * =====================================
 * Generates annotated high-resolution PNG exports preserving native image resolution
 * and exact YOLO bounding box coordinates.
 * Features:
 * 1. OffscreenCanvas with HTMLCanvasElement fallback.
 * 2. Native resolution scaling (no CSS containment compression).
 * 3. Color-coded bounding boxes per canonical sushi class.
 * 4. High-contrast labels with confidence and estimated kcal.
 */

import { DishDetectionItem } from "@/types/api";

export const CANVAS_CLASS_HEX_COLORS: Record<string, string> = {
  aburi_salmon_nigiri: "#f59e0b", // Amber
  aburi_salmon_nigiri_mayo: "#fbbf24", // Warm Yellow
  corn_mayo_gunkan: "#eab308", // Golden Yellow
  gunkan_nori: "#94a3b8", // Slate (Subsumed component)
  kani_nigiri: "#ef4444", // Red / Crab
  kani_salad_inari: "#d97706", // Brownish Amber
  kappa_maki: "#22c55e", // Emerald / Cucumber Green
  tamago_kani_uramaki: "#f97316", // Orange
  tamago_maki: "#a855f7", // Purple
  tamago_nigiri: "#eab308", // Egg Yellow
  tobiko_gunkan: "#f43f5e", // Rose / Roe Red
};

export function getClassHexColor(className: string): string {
  return CANVAS_CLASS_HEX_COLORS[className] || "#38bdf8"; // Sky Blue default
}

/**
 * Creates an OffscreenCanvas if supported by the browser, otherwise falls back
 * to a standard HTMLCanvasElement.
 */
export function createExportCanvas(width: number, height: number): {
  canvas: OffscreenCanvas | HTMLCanvasElement;
  ctx: OffscreenCanvasRenderingContext2D | CanvasRenderingContext2D;
} {
  if (typeof OffscreenCanvas !== "undefined") {
    const canvas = new OffscreenCanvas(width, height);
    const ctx = canvas.getContext("2d");
    if (ctx) {
      return { canvas, ctx };
    }
  }

  if (typeof document !== "undefined") {
    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    const ctx = canvas.getContext("2d");
    if (ctx) {
      return { canvas, ctx };
    }
  }

  throw new Error("Neither OffscreenCanvas nor HTMLCanvasElement is supported in this environment.");
}

/**
 * Converts canvas to PNG Blob with support for both OffscreenCanvas and HTMLCanvasElement.
 */
export async function exportCanvasToPngBlob(
  canvas: OffscreenCanvas | HTMLCanvasElement
): Promise<Blob> {
  if ("convertToBlob" in canvas && typeof canvas.convertToBlob === "function") {
    return await canvas.convertToBlob({ type: "image/png" });
  }

  if ("toBlob" in canvas && typeof canvas.toBlob === "function") {
    return new Promise<Blob>((resolve, reject) => {
      canvas.toBlob((blob) => {
        if (blob) {
          resolve(blob);
        } else {
          reject(new Error("Failed to export HTMLCanvasElement to PNG blob"));
        }
      }, "image/png");
    });
  }

  throw new Error("Canvas does not support blob export");
}

export interface RenderAnnotationOptions {
  imageSource: CanvasImageSource;
  width: number;
  height: number;
  detections: DishDetectionItem[];
}

/**
 * Renders base image and scientific bounding box annotations onto a native resolution canvas.
 */
export async function renderAnnotatedSushiImage(
  options: RenderAnnotationOptions
): Promise<Blob> {
  const { imageSource, width, height, detections } = options;

  const { canvas, ctx } = createExportCanvas(width, height);

  // 1. Draw base image without scaling distortion
  ctx.drawImage(imageSource, 0, 0, width, height);

  // Scaled styling parameters proportional to image resolution
  const lineWidth = Math.max(2, Math.round(width / 320));
  const fontSize = Math.max(12, Math.round(width / 48));
  const paddingX = Math.round(fontSize * 0.4);
  const paddingY = Math.round(fontSize * 0.25);
  ctx.font = `600 ${fontSize}px sans-serif`;

  // 2. Draw annotations for each detection
  for (const det of detections) {
    const [x1, y1, x2, y2] = det.bbox;
    const boxW = Math.max(1, x2 - x1);
    const boxH = Math.max(1, y2 - y1);
    const isExcluded = det.excluded_from_total;
    const strokeColor = isExcluded ? "#94a3b8" : getClassHexColor(det.detected_class);

    ctx.save();

    // Box stroke
    ctx.lineWidth = lineWidth;
    ctx.strokeStyle = strokeColor;
    if (isExcluded) {
      ctx.setLineDash([lineWidth * 3, lineWidth * 2]);
    } else {
      ctx.setLineDash([]);
    }
    ctx.strokeRect(x1, y1, boxW, boxH);

    // Label content
    const confPct = Math.round(det.detection_confidence * 100);
    const kcalStr =
      det.estimated_kcal !== null ? `${det.estimated_kcal.toFixed(1)} kcal` : "Excluded";
    const labelText = isExcluded
      ? `#${det.detection_id} ${det.detected_class} (${confPct}%) [SUBSUMED]`
      : `#${det.detection_id} ${det.detected_class} (${confPct}%) • ${kcalStr}`;

    const textMetrics = ctx.measureText(labelText);
    const badgeW = textMetrics.width + paddingX * 2;
    const badgeH = fontSize + paddingY * 2;

    // Position badge above box if possible, otherwise inside top
    let badgeY = y1 - badgeH - lineWidth;
    if (badgeY < 0) {
      badgeY = y1 + lineWidth;
    }
    const badgeX = Math.max(0, Math.min(x1, width - badgeW));

    // Badge background
    ctx.fillStyle = "rgba(15, 23, 42, 0.88)";
    ctx.fillRect(badgeX, badgeY, badgeW, badgeH);

    // Badge border
    ctx.strokeStyle = strokeColor;
    ctx.lineWidth = 1;
    ctx.setLineDash([]);
    ctx.strokeRect(badgeX, badgeY, badgeW, badgeH);

    // Badge text
    ctx.fillStyle = isExcluded ? "#cbd5e1" : "#ffffff";
    ctx.fillText(labelText, badgeX + paddingX, badgeY + badgeH - paddingY - 1);

    ctx.restore();
  }

  // 3. Export PNG blob
  return await exportCanvasToPngBlob(canvas);
}

