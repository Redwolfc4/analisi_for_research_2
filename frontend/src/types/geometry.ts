/**
 * Geometry & Canvas Coordinate Types
 * ==================================
 * Math contracts for bounding box calculations and viewport scaling.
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

export type BBoxInput =
  | [number, number, number, number]
  | { x1: number; y1: number; x2: number; y2: number };

