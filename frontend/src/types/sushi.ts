/**
 * Sushi Domain Types
 * ==================
 * Domain models for sushi classes, categories, recipes, samples, and nutritional breakdowns.
 */

export type SushiCategory =
  | "Nigiri"
  | "Gunkan"
  | "Maki"
  | "Uramaki"
  | "Inari"
  | "Component";

export interface ClassColorStyle {
  border: string;
  bg: string;
  text: string;
  badgeBorder: string;
  hex?: string;
}

export interface ClassVisualConfig {
  id: number;
  canonicalName: string;
  displayName: string;
  category: SushiCategory;
  hexColor: string;
  tailwind: ClassColorStyle;
}

export interface GoldenPlateDetection {
  id: number;
  class: string;
  conf: number;
  bbox: {
    left: number; // percentage (0 - 100)
    top: number;
    width: number;
    height: number;
  };
  weightG: number;
  kcal: number;
  shariG: number;
  toppingG: number;
  toppingName: string;
  noriG: number;
  fdcId: string;
}

export interface GoldenPlateMetadata {
  plateId: string;
  filename: string;
  totalPieces: number;
  referenceWeightG: number;
  estimatedKcalB2: number;
  baselineMethod: string;
  inferenceSpeedMs: number;
}

export interface RecipeRow {
  classId: number;
  canonicalClass: string;
  category: SushiCategory;
  shariWeightG: number;
  toppingName: string;
  toppingWeightG: number;
  noriWeightG: number;
  sauceName?: string;
  sauceWeightG?: number;
  totalWeightG: number;
  b2Kcal: number;
  b1DensityKcal100g: number;
  b0Kcal?: number;
  fdcIdShari: string;
  fdcIdTopping: string;
  validityStatus: string;
}

export interface Public10Component {
  name: string;
  role: string;
  refKcal100g: number;
  source: string;
}

export interface SushiClassItem {
  id: number;
  name: string;
  category: "Nigiri" | "Gunkan" | "Maki" | "Uramaki" | "Inari";
  shariWeightG: number;
  toppingName: string;
  toppingWeightG: number;
  noriWeightG: number;
  sauceName?: string;
  sauceWeightG?: number;
  totalWeightG: number;
  b2Kcal: number;
  b1Density: number;
  b0Kcal?: number;
  fdcId: string;
  imageSrc: string;
}

export interface ClassEnergyAggregate {
  className: string;
  pieceCount: number;
  totalKcal: number;
  percentage: number;
}

export interface ToppingAttributionItem {
  name: string;
  weightG: number;
  energyKcal: number;
  refId: string;
  energyDensityKcal100g: number;
  piecesCount: number;
}
