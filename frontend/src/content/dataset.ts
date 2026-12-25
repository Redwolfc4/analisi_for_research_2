import type { SushiCategory, SushiClassItem } from "@/types";
import { SUSHI_RECIPES } from "@/data/sushiRecipes";

export type { SushiClassItem };

// One photo per category. A photo illustrates the category, not the exact class.
const CATEGORY_IMAGE: Record<SushiCategory, string> = {
  Nigiri: "/images/gallery/nigiri-assortment.jpg",
  Gunkan: "/images/gallery/gunkan-inari.jpg",
  Maki: "/images/gallery/maki-platter.jpg",
  Uramaki: "/images/gallery/uramaki-rolls.jpg",
  Inari: "/images/gallery/gunkan-inari.jpg",
  Component: "/images/gallery/commercial-plate.jpg",
};

export const SUSHI_CLASSES: SushiClassItem[] = SUSHI_RECIPES.map((recipe) => ({
  ...recipe,
  imageSrc: CATEGORY_IMAGE[recipe.category],
}));

export const DATASET_SPLITS = {
  train: { images: 2664, boxes: 12812 },
  validation: { images: 549, boxes: 2345 },
  test: { images: 484, boxes: 2800 },
} as const;

/** Shown wherever the energy of a gunkan is displayed. */
export const BASE_ENERGY_NOTE = "Base energy (rice and nori). Topping not included.";
