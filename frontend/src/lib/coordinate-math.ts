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

import {
  getClassColor as getCanonicalClassColor,
  CANONICAL_CLASSES,
} from "@/constants/classes";

/**
 * Color mapping palette for canonical Private11 sushi classes.
 * Unified with the single authoritative source of truth in `@/constants/classes`.
 */
export const CLASS_COLOR_MAP: Record<string, { border: string; bg: string; text: string }> =
  Object.fromEntries(
    Object.entries(CANONICAL_CLASSES).map(([key, val]) => [
      key,
      {
        border: val.tailwind.border,
        bg: val.tailwind.bg,
        text: val.tailwind.text,
      },
    ])
  );

export function getClassColor(className: string): {
  border: string;
  bg: string;
  text: string;
} {
  return getCanonicalClassColor(className);
}

