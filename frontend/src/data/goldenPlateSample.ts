/**
 * Golden Plate #0344 Ground Truth & Sample Inspection Data
 * ========================================================
 * Representative test plate from private11 test set:
 * File: private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg
 * Metrics: 7 detected sushi pieces, 194.0g total reference weight, 274.89 kcal (Baseline B2).
 */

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

export const GOLDEN_PLATE_METADATA = {
  plateId: "#0344",
  filename: "private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg",
  totalPieces: 7,
  referenceWeightG: 194.0,
  estimatedKcalB2: 274.89,
  sampleImageUrl: "/images/hero/hero-sushi-plate.jpg",
  valBatchImageUrl: "/images/hero/val_batch0_labels.jpg",
} as const;

export const GOLDEN_PLATE_DETECTIONS: GoldenPlateDetection[] = [
  {
    id: 1,
    class: "aburi_salmon_nigiri",
    conf: 0.94,
    bbox: { left: 48.8, top: 65.9, width: 7.6, height: 20.5 },
    weightG: 34.0,
    kcal: 55.12,
    shariG: 20.0,
    toppingG: 14.0,
    toppingName: "Atlantic Salmon Seared",
    noriG: 0.0,
    fdcId: "FDC:175167",
  },
  {
    id: 2,
    class: "kani_nigiri",
    conf: 0.93,
    bbox: { left: 53.0, top: 15.3, width: 7.8, height: 24.1 },
    weightG: 34.0,
    kcal: 41.32,
    shariG: 20.0,
    toppingG: 13.0,
    toppingName: "Kani Imitation Crab",
    noriG: 1.0,
    fdcId: "FDC:174205",
  },
  {
    id: 3,
    class: "corn_mayo_gunkan",
    conf: 0.91,
    bbox: { left: 20.4, top: 62.3, width: 11.4, height: 18.3 },
    weightG: 36.0,
    kcal: 68.4,
    shariG: 19.0,
    toppingG: 11.0,
    toppingName: "Sweet Corn & Mayo",
    noriG: 2.0,
    fdcId: "FDC:169999",
  },
  {
    id: 4,
    class: "tobiko_gunkan",
    conf: 0.83,
    bbox: { left: 24.7, top: 15.7, width: 11.2, height: 12.2 },
    weightG: 36.0,
    kcal: 52.09,
    shariG: 19.0,
    toppingG: 15.0,
    toppingName: "Flying Fish Roe (Tobiko)",
    noriG: 2.0,
    fdcId: "MEXT:10204",
  },
  {
    id: 5,
    class: "kappa_maki",
    conf: 0.89,
    bbox: { left: 75.9, top: 46.7, width: 7.5, height: 10.1 },
    weightG: 18.0,
    kcal: 19.32,
    shariG: 12.0,
    toppingG: 5.0,
    toppingName: "Japanese Cucumber (Kyuri)",
    noriG: 1.0,
    fdcId: "FDC:169225",
  },
  {
    id: 6,
    class: "kappa_maki",
    conf: 0.88,
    bbox: { left: 78.5, top: 58.0, width: 6.8, height: 9.8 },
    weightG: 18.0,
    kcal: 19.32,
    shariG: 12.0,
    toppingG: 5.0,
    toppingName: "Japanese Cucumber (Kyuri)",
    noriG: 1.0,
    fdcId: "FDC:169225",
  },
  {
    id: 7,
    class: "tamago_nigiri",
    conf: 0.92,
    bbox: { left: 63.2, top: 18.0, width: 8.5, height: 21.0 },
    weightG: 38.0,
    kcal: 55.15,
    shariG: 20.0,
    toppingG: 17.0,
    toppingName: "Japanese Egg Omelet (Tamago)",
    noriG: 1.0,
    fdcId: "MEXT:12004",
  },
];

