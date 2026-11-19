/**
 * Coordinate Math & Viewport Transformation Module
 * =================================================
 * Mathematically transforms original image coordinates to rendered screen pixels
 * using `object-fit: contain` geometry with horizontal/vertical centering offsets.
 */

export interface ContainerDimensions {
  width: number;
  height: number;
}

export interface OriginalDimensions {
  width: number;
  height: number;
}

export interface RenderedGeometry {
  scale: number;
  offsetX: number;
  offsetY: number;
  renderedWidth: number;
  renderedHeight: number;
}

export interface ScreenBoundingBox {
  left: number;
  top: number;
  width: number;
  height: number;
}

/**
 * Calculates the exact rendered geometry for an image displayed within a container
 * using `object-fit: contain`.
 */
export function calculateContainGeometry(
  container: ContainerDimensions,
  original: OriginalDimensions
): RenderedGeometry {
  if (
    container.width <= 0 ||
    container.height <= 0 ||
    original.width <= 0 ||
    original.height <= 0
  ) {
    return {
      scale: 1,
      offsetX: 0,
      offsetY: 0,
      renderedWidth: 0,
      renderedHeight: 0,
    };
  }

  const scale = Math.min(
    container.width / original.width,
    container.height / original.height
  );

  const renderedWidth = original.width * scale;
  const renderedHeight = original.height * scale;

  const offsetX = (container.width - renderedWidth) / 2;
  const offsetY = (container.height - renderedHeight) / 2;

  return {
    scale,
    offsetX,
    offsetY,
    renderedWidth,
    renderedHeight,
  };
}

export type BBoxInput =
  | [number, number, number, number]
  | { x1: number; y1: number; x2: number; y2: number };

/**
 * Transforms an original image bounding box into screen pixel coordinates.
 */
export function transformBoundingBox(
  box: BBoxInput,
  geometry: RenderedGeometry
): ScreenBoundingBox {
  const x1 = Array.isArray(box) ? box[0] : box.x1;
  const y1 = Array.isArray(box) ? box[1] : box.y1;
  const x2 = Array.isArray(box) ? box[2] : box.x2;
  const y2 = Array.isArray(box) ? box[3] : box.y2;

  const left = geometry.offsetX + x1 * geometry.scale;
  const top = geometry.offsetY + y1 * geometry.scale;
  const width = (x2 - x1) * geometry.scale;
  const height = (y2 - y1) * geometry.scale;

  return {
    left,
    top,
    width,
    height,
  };
}

/**
 * Color mapping palette for canonical Private11 sushi classes.
 * Consistent, distinct, and high-contrast on dark backgrounds.
 */
export const CLASS_COLOR_MAP: Record<string, { border: string; bg: string; text: string }> = {
  salmon_nigiri: {
    border: "border-orange-500",
    bg: "bg-orange-500/20",
    text: "text-orange-400",
  },
  aburi_salmon_nigiri: {
    border: "border-amber-500",
    bg: "bg-amber-500/20",
    text: "text-amber-400",
  },
  tamago_nigiri: {
    border: "border-yellow-400",
    bg: "bg-yellow-400/20",
    text: "text-yellow-300",
  },
  tuna_maki: {
    border: "border-red-500",
    bg: "bg-red-500/20",
    text: "text-red-400",
  },
  tobiko_gunkan: {
    border: "border-rose-500",
    bg: "bg-rose-500/20",
    text: "text-rose-400",
  },
  inari_sushi: {
    border: "border-yellow-600",
    bg: "bg-yellow-600/20",
    text: "text-yellow-500",
  },
  kani_nigiri: {
    border: "border-pink-500",
    bg: "bg-pink-500/20",
    text: "text-pink-400",
  },
  saba_nigiri: {
    border: "border-blue-400",
    bg: "bg-blue-400/20",
    text: "text-blue-300",
  },
  ebi_nigiri: {
    border: "border-cyan-400",
    bg: "bg-cyan-400/20",
    text: "text-cyan-300",
  },
  unagi_nigiri: {
    border: "border-amber-700",
    bg: "bg-amber-700/20",
    text: "text-amber-600",
  },
  gunkan_nori: {
    border: "border-emerald-500 border-dashed",
    bg: "bg-emerald-500/10",
    text: "text-emerald-400",
  },
};

export function getClassColor(className: string) {
  return (
    CLASS_COLOR_MAP[className] || {
      border: "border-sky-400",
      bg: "bg-sky-400/20",
      text: "text-sky-300",
    }
  );
}
