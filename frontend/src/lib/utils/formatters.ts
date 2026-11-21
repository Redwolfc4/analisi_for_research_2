/**
 * Pure Numeric & String Formatters
 * =================================
 * Deterministic helper utilities for formatting nutritional and mathematical outputs.
 */

export function formatKcal(kcal: number | null | undefined): string {
  if (kcal === null || kcal === undefined || isNaN(kcal)) return "—";
  return `${kcal.toFixed(2)} kcal`;
}

export function formatGrams(grams: number | null | undefined): string {
  if (grams === null || grams === undefined || isNaN(grams)) return "—";
  return `${grams.toFixed(1)} g`;
}

export function formatPercent(ratio: number | null | undefined): string {
  if (ratio === null || ratio === undefined || isNaN(ratio)) return "—";
  return `${Math.round(ratio * 100)}%`;
}

export function formatMs(ms: number | null | undefined): string {
  if (ms === null || ms === undefined || isNaN(ms)) return "—";
  return `${ms.toFixed(1)} ms`;
}

