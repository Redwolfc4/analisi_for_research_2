/**
 * Sushi AI - Research CSV Formatter
 * =================================
 * Formats detection items into tabular CSV adhering strictly to:
 * 1. RFC 4180 escaping rules.
 * 2. Proper null handling (null/undefined mapped to empty string "", never 0).
 * 3. CSV Formula Injection (DDE) prevention.
 */

import { DishDetectionItem } from "@/types/api";

const CSV_FORMULA_INJECTION_PREFIXES = ["=", "+", "-", "@", "\t", "\r"];

/**
 * Sanitizes a cell string to prevent CSV formula injection / DDE attacks.
 * If the string starts with an active formula character, it is safely prefixed with a single quote (').
 */
export function sanitizeForCsvFormulaInjection(value: string): string {
  if (!value) return value;
  const firstChar = value.charAt(0);
  if (CSV_FORMULA_INJECTION_PREFIXES.includes(firstChar)) {
    return `'${value}`;
  }
  return value;
}

/**
 * Escapes a cell value according to RFC 4180.
 * Wraps in double quotes if it contains commas, double quotes, or newlines.
 * Internal double quotes are escaped as `""`.
 */
export function escapeCsvCell(raw: unknown): string {
  if (raw === null || raw === undefined) {
    return "";
  }

  let str = String(raw);

  // Apply CSV formula injection protection for string cells
  str = sanitizeForCsvFormulaInjection(str);

  // RFC 4180 quoting
  if (
    str.includes(",") ||
    str.includes('"') ||
    str.includes("\n") ||
    str.includes("\r") ||
    str.startsWith("'")
  ) {
    return `"${str.replace(/"/g, '""')}"`;
  }

  return str;
}

export const CSV_RESEARCH_HEADERS: string[] = [
  "detection_id",
  "detected_class",
  "class_id",
  "confidence",
  "bbox_x1",
  "bbox_y1",
  "bbox_x2",
  "bbox_y2",
  "estimated_quantity",
  "reference_weight_g",
  "actual_weight_g",
  "estimated_kcal",
  "contribution_to_total_kcal",
  "excluded_from_total",
  "suppression_reason",
  "shari_weight_g",
  "shari_kcal",
  "topping_weight_g",
  "topping_name",
  "topping_kcal",
  "nori_weight_g",
  "nori_kcal",
  "sauce_weight_g",
  "sauce_kcal",
  "shari_ref_id",
  "topping_ref_id",
  "nori_ref_id",
  "sauce_ref_id",
  "validity_status",
  "nutrition_provenance",
  "weight_provenance",
  "energy_scope",
];

/**
 * Formats an array of DishDetectionItem into standard CSV string.
 */
export function formatDetectionsToCsv(detections: DishDetectionItem[]): string {
  const rows: string[] = [];

  // Header row
  rows.push(CSV_RESEARCH_HEADERS.map(escapeCsvCell).join(","));

  for (const det of detections) {
    const comp = det.components_breakdown;
    const bbox = det.bbox || [0, 0, 0, 0];

    const cells: unknown[] = [
      det.detection_id,
      det.detected_class,
      det.class_id,
      det.detection_confidence,
      bbox[0],
      bbox[1],
      bbox[2],
      bbox[3],
      det.estimated_quantity,
      det.reference_weight_g,
      det.actual_weight_g, // null -> ""
      det.estimated_kcal,
      det.contribution_to_total_kcal,
      det.excluded_from_total,
      det.suppression_reason, // null -> ""
      comp?.shari_weight_g ?? null,
      comp?.shari_kcal ?? null,
      comp?.topping_weight_g ?? null,
      comp?.topping_name ?? null,
      comp?.topping_kcal ?? null,
      comp?.nori_weight_g ?? null,
      comp?.nori_kcal ?? null,
      comp?.sauce_weight_g ?? null,
      comp?.sauce_kcal ?? null,
      comp?.shari_ref_id ?? null,
      comp?.topping_ref_id ?? null,
      comp?.nori_ref_id ?? null,
      comp?.sauce_ref_id ?? null,
      det.validity_status,
      det.nutrition_provenance,
      det.weight_provenance,
      det.energy_scope ?? null,
    ];

    rows.push(cells.map(escapeCsvCell).join(","));
  }

  return rows.join("\r\n");
}

