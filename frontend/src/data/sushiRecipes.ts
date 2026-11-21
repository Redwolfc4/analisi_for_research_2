/**
 * Sushi Recipe & Nutrition Reference Data (11 Canonical Private11 Classes)
 * =======================================================================
 * Reference deconstructed recipes based on USDA FoodData Central (FDC SR Legacy)
 * and MEXT Japan Food Composition Tables (8th Revised Edition 2020).
 *
 * Source of Truth: backend/data/schemas/usda_verified_nutrition_reference.csv
 */

export interface RecipeRow {
  classId: number;
  canonicalClass: string;
  category: "Nigiri" | "Gunkan" | "Maki" | "Uramaki" | "Inari" | "Component";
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

export const SUSHI_RECIPES: RecipeRow[] = [
  {
    classId: 0,
    canonicalClass: "aburi_salmon_nigiri",
    category: "Nigiri",
    shariWeightG: 20.0,
    toppingName: "Atlantic salmon seared",
    toppingWeightG: 14.0,
    noriWeightG: 0.0,
    totalWeightG: 34.0,
    b2Kcal: 55.12,
    b1DensityKcal100g: 162.12,
    b0Kcal: 52.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:175167",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 1,
    canonicalClass: "aburi_salmon_nigiri_mayo",
    category: "Nigiri",
    shariWeightG: 20.0,
    toppingName: "Atlantic salmon seared",
    toppingWeightG: 14.0,
    noriWeightG: 0.0,
    sauceName: "Mayonnaise regular",
    sauceWeightG: 4.0,
    totalWeightG: 38.0,
    b2Kcal: 82.32,
    b1DensityKcal100g: 216.63,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:175167",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 2,
    canonicalClass: "corn_mayo_gunkan",
    category: "Gunkan",
    shariWeightG: 19.0,
    toppingName: "Sweet corn cooked",
    toppingWeightG: 11.0,
    noriWeightG: 2.0,
    sauceName: "Mayonnaise regular",
    sauceWeightG: 4.0,
    totalWeightG: 36.0,
    b2Kcal: 68.4,
    b1DensityKcal100g: 190.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:169999",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 3,
    canonicalClass: "gunkan_nori",
    category: "Component",
    shariWeightG: 19.0,
    toppingName: "None (Component Wrapper)",
    toppingWeightG: 0.0,
    noriWeightG: 3.0,
    totalWeightG: 22.0,
    b2Kcal: 33.61,
    b1DensityKcal100g: 152.77,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "MEXT:09004",
    validityStatus: "AMBIGUOUS_COMPONENT",
  },
  {
    classId: 4,
    canonicalClass: "kani_nigiri",
    category: "Nigiri",
    shariWeightG: 20.0,
    toppingName: "Kani imitation crab",
    toppingWeightG: 13.0,
    noriWeightG: 1.0,
    totalWeightG: 34.0,
    b2Kcal: 41.32,
    b1DensityKcal100g: 121.53,
    b0Kcal: 40.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:174205",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 5,
    canonicalClass: "kani_salad_inari",
    category: "Inari",
    shariWeightG: 24.0,
    toppingName: "Inari pouch + Kani Mayo",
    toppingWeightG: 24.0,
    noriWeightG: 0.0,
    totalWeightG: 48.0,
    b2Kcal: 100.86,
    b1DensityKcal100g: 210.13,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:174205",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 6,
    canonicalClass: "kappa_maki",
    category: "Maki",
    shariWeightG: 12.0,
    toppingName: "Cucumber fresh",
    toppingWeightG: 5.0,
    noriWeightG: 1.0,
    totalWeightG: 18.0,
    b2Kcal: 19.32,
    b1DensityKcal100g: 107.33,
    b0Kcal: 25.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:169225",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 7,
    canonicalClass: "tamago_kani_uramaki",
    category: "Uramaki",
    shariWeightG: 18.0,
    toppingName: "Egg omelet + Kani",
    toppingWeightG: 11.0,
    noriWeightG: 1.0,
    totalWeightG: 30.0,
    b2Kcal: 40.36,
    b1DensityKcal100g: 134.53,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "MEXT:12004",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 8,
    canonicalClass: "tamago_maki",
    category: "Maki",
    shariWeightG: 12.0,
    toppingName: "Japanese egg omelet",
    toppingWeightG: 6.0,
    noriWeightG: 1.0,
    totalWeightG: 19.0,
    b2Kcal: 27.81,
    b1DensityKcal100g: 146.37,
    b0Kcal: 30.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "MEXT:12004",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 9,
    canonicalClass: "tamago_nigiri",
    category: "Nigiri",
    shariWeightG: 20.0,
    toppingName: "Japanese egg omelet",
    toppingWeightG: 17.0,
    noriWeightG: 1.0,
    totalWeightG: 38.0,
    b2Kcal: 55.15,
    b1DensityKcal100g: 145.13,
    b0Kcal: 60.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "MEXT:12004",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 10,
    canonicalClass: "tobiko_gunkan",
    category: "Gunkan",
    shariWeightG: 19.0,
    toppingName: "Flying fish roe",
    toppingWeightG: 15.0,
    noriWeightG: 2.0,
    totalWeightG: 36.0,
    b2Kcal: 52.09,
    b1DensityKcal100g: 144.69,
    b0Kcal: 45.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "MEXT:10204",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
];

export interface Public10Component {
  name: string;
  role: string;
  refKcal100g: number;
  source: string;
}

export const PUBLIC10_CLASSES: Public10Component[] = [
  { name: "salmon", role: "Topping Utama", refKcal100g: 208, source: "USDA FDC 175167" },
  { name: "tuna", role: "Topping Utama", refKcal100g: 144, source: "USDA FDC 175168" },
  { name: "prawn", role: "Topping Utama", refKcal100g: 99, source: "USDA FDC 175179" },
  { name: "tamago", role: "Topping / Isian", refKcal100g: 154, source: "USDA FDC 172185" },
  { name: "unagi", role: "Topping Panggang", refKcal100g: 255, source: "MEXT Japan 10234" },
  { name: "nori", role: "Pembungkus", refKcal100g: 297, source: "MEXT Japan 09004" },
  { name: "rice_shari", role: "Basis Nasi Cuka", refKcal100g: 130, source: "USDA FDC 168930" },
  { name: "cucumber", role: "Sayuran Segar", refKcal100g: 15, source: "USDA FDC 168409" },
  { name: "avocado", role: "Topping Nabati", refKcal100g: 160, source: "USDA FDC 171705" },
  { name: "tobiko", role: "Telur Ikan Roe", refKcal100g: 143, source: "USDA FDC 175132" },
];

