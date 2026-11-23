"use client";

import React from "react";
import { RecipeRow, Public10Component } from "@/data/sushiRecipes";
import {
  Modal,
  ModalHeader,
  ModalTitle,
  ModalDescription,
  ModalBody,
  ModalFooter,
} from "@/components/ui/Modal";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import {
  Scale,
  Flame,
  Database,
  Layers,
  Sparkles,
  Info,
  CheckCircle2,
} from "lucide-react";

export interface RecipeDetailModalProps {
  recipe: RecipeRow | null;
  publicComponent?: Public10Component | null;
  isOpen: boolean;
  onClose: () => void;
}

const RECIPE_IMAGE_MAP: Record<string, string> = {
  aburi_salmon_nigiri: "/images/hero/hero-sushi-plate.jpg",
  aburi_salmon_nigiri_mayo: "/images/gallery/nigiri-assortment.jpg",
  corn_mayo_gunkan: "/images/gallery/gunkan-inari.jpg",
  gunkan_nori: "/images/gallery/gunkan-inari.jpg",
  kani_nigiri: "/images/gallery/commercial-plate.jpg",
  kani_salad_inari: "/images/gallery/gunkan-inari.jpg",
  kappa_maki: "/images/gallery/maki-platter.jpg",
  tamago_kani_uramaki: "/images/gallery/uramaki-rolls.jpg",
  tamago_maki: "/images/gallery/maki-platter.jpg",
  tamago_nigiri: "/images/hero/hero-sushi-plate.jpg",
  tobiko_gunkan: "/images/gallery/commercial-plate.jpg",
};

const CATEGORY_FALLBACK_IMAGES: Record<string, string> = {
  Nigiri: "/images/gallery/nigiri-assortment.jpg",
  Gunkan: "/images/gallery/gunkan-inari.jpg",
  Maki: "/images/gallery/maki-platter.jpg",
  Uramaki: "/images/gallery/uramaki-rolls.jpg",
  Inari: "/images/gallery/gunkan-inari.jpg",
  Component: "/images/gallery/commercial-plate.jpg",
};

const PUBLIC10_IMAGE_MAP: Record<string, string> = {
  salmon: "/images/gallery/nigiri-assortment.jpg",
  tuna: "/images/gallery/nigiri-assortment.jpg",
  prawn: "/images/hero/hero-sushi-plate.jpg",
  tamago: "/images/gallery/maki-platter.jpg",
  unagi: "/images/gallery/commercial-plate.jpg",
  nori: "/images/gallery/gunkan-inari.jpg",
  rice_shari: "/images/hero/hero-sushi-plate.jpg",
  cucumber: "/images/gallery/maki-platter.jpg",
  avocado: "/images/gallery/uramaki-rolls.jpg",
  tobiko: "/images/gallery/gunkan-inari.jpg",
};

export const RecipeDetailModal: React.FC<RecipeDetailModalProps> = ({
  recipe,
  publicComponent,
  isOpen,
  onClose,
}) => {
  if (!isOpen || (!recipe && !publicComponent)) return null;

  // Render for Public10 Component if recipe is null
  if (!recipe && publicComponent) {
    const componentImageSrc =
      PUBLIC10_IMAGE_MAP[publicComponent.name] ||
      "/images/hero/hero-sushi-plate.jpg";

    return (
      <Modal isOpen={isOpen} onClose={onClose} size="lg">
        {/* Header */}
        <ModalHeader onClose={onClose}>
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-xl bg-orange-50 dark:bg-rose-950/40 text-[#E15B46] border border-[#FDBA74]/40 dark:border-rose-900/40 shrink-0">
              <Database className="w-5 h-5" />
            </div>
            <div>
              <ModalTitle className="font-mono text-base">
                {publicComponent.name}
              </ModalTitle>
              <ModalDescription>
                Komponen Anatomi Dasar (Public10)
              </ModalDescription>
            </div>
          </div>
        </ModalHeader>

        {/* Body */}
        <ModalBody className="p-6 space-y-5">
          {/* Component Visual Image Preview */}
          <div className="relative w-full h-36 rounded-xl overflow-hidden border border-slate-200 dark:border-slate-800 bg-slate-100 dark:bg-slate-950 group shadow-inner">
            <img
              src={componentImageSrc}
              alt={publicComponent.name}
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
              loading="lazy"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-slate-950/80 via-slate-950/20 to-transparent flex items-end p-3">
              <span className="text-xs text-white font-medium flex items-center gap-1.5 drop-shadow-sm">
                <Sparkles className="w-3.5 h-3.5 text-[#E15B46]" />
                Visual Anatomi Bahan:{" "}
                <strong className="font-mono text-orange-200">
                  {publicComponent.name}
                </strong>
              </span>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950/60 border border-slate-200/80 dark:border-slate-800">
              <span className="text-[11px] text-slate-500 dark:text-slate-400 block mb-1">
                Peran Anatomi
              </span>
              <span className="text-sm font-semibold text-slate-900 dark:text-slate-100">
                {publicComponent.role}
              </span>
            </div>
            <div className="p-3.5 rounded-xl bg-[#FFF1EE]/50 dark:bg-rose-950/20 border border-[#FDBA74]/40 dark:border-rose-900/40">
              <span className="text-[11px] text-[#E15B46] dark:text-[#FF7A66] block mb-1">
                Densitas Energi
              </span>
              <span className="text-lg font-bold font-mono text-[#E15B46]">
                {publicComponent.refKcal100g}{" "}
                <span className="text-xs font-normal">kcal / 100g</span>
              </span>
            </div>
          </div>

          <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950/60 border border-slate-200/80 dark:border-slate-800 space-y-2">
            <span className="text-xs font-semibold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
              <Info className="w-4 h-4 text-[#E15B46]" />
              Sumber Ground Truth Resmi:
            </span>
            <p className="text-xs text-slate-600 dark:text-slate-400 font-mono">
              {publicComponent.source}
            </p>
          </div>
        </ModalBody>

        {/* Footer */}
        <ModalFooter className="justify-end">
          <Button variant="outline" size="sm" onClick={onClose}>
            Tutup
          </Button>
        </ModalFooter>
      </Modal>
    );
  }

  if (!recipe) return null;

  const recipeImageSrc =
    RECIPE_IMAGE_MAP[recipe.canonicalClass] ||
    CATEGORY_FALLBACK_IMAGES[recipe.category] ||
    "/images/hero/hero-sushi-plate.jpg";

  // Calculations for proportions
  const shariPct = Math.round((recipe.shariWeightG / recipe.totalWeightG) * 100);
  const toppingPct = Math.round((recipe.toppingWeightG / recipe.totalWeightG) * 100);
  const saucePct = recipe.sauceWeightG
    ? Math.round((recipe.sauceWeightG / recipe.totalWeightG) * 100)
    : 0;
  const noriPct = Math.round((recipe.noriWeightG / recipe.totalWeightG) * 100);

  return (
    <Modal isOpen={isOpen} onClose={onClose} size="3xl">
      {/* Header */}
      <ModalHeader onClose={onClose}>
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-[#FFF1EE] dark:bg-rose-950/40 text-[#E15B46] border border-[#FDBA74]/40 dark:border-rose-900/40 flex items-center justify-center shrink-0">
            <Layers className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <ModalTitle className="font-mono text-base sm:text-lg">
                {recipe.canonicalClass}
              </ModalTitle>
              <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                ID #{recipe.classId}
              </span>
            </div>
            <div className="flex items-center gap-2 mt-0.5">
              <Badge variant="info" size="sm">
                {recipe.category}
              </Badge>
              <span className="text-[11px] text-slate-500 dark:text-slate-400">
                Status:{" "}
                <strong className="text-emerald-600 dark:text-emerald-400 font-mono">
                  {recipe.validityStatus}
                </strong>
              </span>
            </div>
          </div>
        </div>
      </ModalHeader>

      {/* Scrollable Content Body */}
      <ModalBody className="p-6 space-y-6">
        {/* Dish Visual Image Banner */}
        <div className="relative w-full h-44 sm:h-48 rounded-2xl overflow-hidden border border-slate-200 dark:border-slate-800 bg-slate-100 dark:bg-slate-950 group shadow-subtle">
          <img
            src={recipeImageSrc}
            alt={recipe.canonicalClass}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
            loading="lazy"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-slate-950/85 via-slate-950/30 to-transparent flex flex-col justify-end p-4">
            <div className="flex items-center justify-between text-white">
              <span className="text-xs sm:text-sm font-semibold flex items-center gap-1.5 drop-shadow-sm">
                <Sparkles className="w-4 h-4 text-[#E15B46]" />
                Visual Sampel Piring Saji Standar
              </span>
              <span className="text-[11px] font-mono bg-white/20 backdrop-blur-xs px-2.5 py-0.5 rounded-full text-slate-100 border border-white/20">
                Porsi Kanonis: {recipe.totalWeightG}g
              </span>
            </div>
          </div>
        </div>
        {/* Tri-Baseline Energy Metrics Summary */}
        <div className="space-y-2.5">
          <h4 className="text-xs font-semibold text-slate-700 dark:text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
            <Flame className="w-4 h-4 text-[#E15B46]" />
            Formulasi Energi Tri-Baseline (B0 / B1 / B2)
          </h4>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 font-mono">
            {/* Baseline B2 (Utama) */}
            <div className="p-3.5 rounded-xl bg-[#FFF1EE]/70 dark:bg-rose-950/30 border border-[#FDBA74]/50 dark:border-rose-900/50 space-y-1">
              <div className="flex items-center justify-between text-[11px]">
                <span className="font-semibold text-[#E15B46] dark:text-[#FF7A66]">
                  B2 (Komponen)
                </span>
                <Badge variant="warning" size="sm">
                  Utama
                </Badge>
              </div>
              <div className="text-xl font-extrabold text-[#E15B46] dark:text-[#FF7A66]">
                {recipe.b2Kcal.toFixed(1)}{" "}
                <span className="text-xs font-normal">kcal</span>
              </div>
              <p className="text-[10px] text-slate-500 dark:text-slate-400 font-sans leading-tight">
                Akumulasi energi shari, topping, nori, &amp; saus.
              </p>
            </div>

            {/* Baseline B1 */}
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-[11px] text-slate-500 dark:text-slate-400 font-semibold block">
                B1 (Densitas Massa)
              </span>
              <div className="text-lg font-bold text-slate-800 dark:text-slate-200">
                {recipe.b1DensityKcal100g.toFixed(1)}{" "}
                <span className="text-xs font-normal">kcal/100g</span>
              </div>
              <p className="text-[10px] text-slate-500 dark:text-slate-400 font-sans leading-tight">
                Densitas energi per 100 gram sajian.
              </p>
            </div>

            {/* Baseline B0 */}
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-[11px] text-slate-500 dark:text-slate-400 font-semibold block">
                B0 (Survei Utuh)
              </span>
              <div className="text-lg font-bold text-slate-800 dark:text-slate-200">
                {recipe.b0Kcal ? `${recipe.b0Kcal.toFixed(1)} kcal` : "N/A (Derived)"}
              </div>
              <p className="text-[10px] text-slate-500 dark:text-slate-400 font-sans leading-tight">
                {recipe.b0Kcal
                  ? `Selisih vs B2: ${(recipe.b2Kcal - recipe.b0Kcal).toFixed(1)} kcal`
                  : "Tidak memiliki data survei flat langsung."}
              </p>
            </div>
          </div>
        </div>

        {/* Component Breakdown Table */}
        <div className="space-y-2.5">
          <h4 className="text-xs font-semibold text-slate-700 dark:text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
            <Scale className="w-4 h-4 text-[#E15B46]" />
            Dekonstruksi Porsi &amp; Spesifikasi Bahan
          </h4>

          <div className="border border-slate-200 dark:border-slate-800 rounded-xl overflow-hidden">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 dark:bg-slate-950/80 text-slate-500 border-b border-slate-200 dark:border-slate-800 font-mono">
                <tr>
                  <th className="py-2.5 px-3.5">Elemen Bahan</th>
                  <th className="py-2.5 px-3.5">Deskripsi Resep</th>
                  <th className="py-2.5 px-3.5 text-right">Bobot (g)</th>
                  <th className="py-2.5 px-3.5 text-center">FDC / MEXT Ref</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {/* Shari */}
                <tr>
                  <td className="py-2.5 px-3.5 font-semibold text-slate-800 dark:text-slate-200">
                    Nasi Cuka (Shari)
                  </td>
                  <td className="py-2.5 px-3.5 text-slate-600 dark:text-slate-400">
                    Beras sushi + cuka beras + gula + garam
                  </td>
                  <td className="py-2.5 px-3.5 font-mono text-right font-medium text-slate-800 dark:text-slate-200">
                    {recipe.shariWeightG}g
                  </td>
                  <td className="py-2.5 px-3.5 text-center font-mono text-[11px] text-slate-500">
                    {recipe.fdcIdShari}
                  </td>
                </tr>

                {/* Topping */}
                <tr>
                  <td className="py-2.5 px-3.5 font-semibold text-slate-800 dark:text-slate-200">
                    Topping Utama
                  </td>
                  <td className="py-2.5 px-3.5 text-slate-600 dark:text-slate-400">
                    {recipe.toppingName}
                  </td>
                  <td className="py-2.5 px-3.5 font-mono text-right font-medium text-slate-800 dark:text-slate-200">
                    {recipe.toppingWeightG}g
                  </td>
                  <td className="py-2.5 px-3.5 text-center font-mono text-[11px] text-slate-500">
                    {recipe.fdcIdTopping}
                  </td>
                </tr>

                {/* Sauce if present */}
                {recipe.sauceName && (
                  <tr>
                    <td className="py-2.5 px-3.5 font-semibold text-slate-800 dark:text-slate-200">
                      Saus / Pelengkap
                    </td>
                    <td className="py-2.5 px-3.5 text-slate-600 dark:text-slate-400">
                      {recipe.sauceName}
                    </td>
                    <td className="py-2.5 px-3.5 font-mono text-right font-medium text-slate-800 dark:text-slate-200">
                      {recipe.sauceWeightG}g
                    </td>
                    <td className="py-2.5 px-3.5 text-center font-mono text-[11px] text-slate-500">
                      FDC:171009
                    </td>
                  </tr>
                )}

                {/* Nori */}
                <tr>
                  <td className="py-2.5 px-3.5 font-semibold text-slate-800 dark:text-slate-200">
                    Rumput Laut (Nori)
                  </td>
                  <td className="py-2.5 px-3.5 text-slate-600 dark:text-slate-400">
                    {recipe.noriWeightG > 0
                      ? "Lembaran nori panggang"
                      : "Tidak menggunakan nori"}
                  </td>
                  <td className="py-2.5 px-3.5 font-mono text-right font-medium text-slate-800 dark:text-slate-200">
                    {recipe.noriWeightG}g
                  </td>
                  <td className="py-2.5 px-3.5 text-center font-mono text-[11px] text-slate-500">
                    MEXT:09004
                  </td>
                </tr>

                {/* Total Weight Summary */}
                <tr className="bg-slate-50/80 dark:bg-slate-950/60 font-semibold border-t-2 border-slate-200 dark:border-slate-800">
                  <td
                    colSpan={2}
                    className="py-2.5 px-3.5 text-slate-900 dark:text-white"
                  >
                    Total Berat Sajian Standar
                  </td>
                  <td className="py-2.5 px-3.5 font-mono text-right text-sm text-[#E15B46]">
                    {recipe.totalWeightG}g
                  </td>
                  <td className="py-2.5 px-3.5 text-center text-[10px] font-sans text-slate-400">
                    100% Porsi
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        {/* Mass Distribution Progress Bar */}
        <div className="space-y-2 p-4 rounded-xl bg-slate-50 dark:bg-slate-950/60 border border-slate-200/80 dark:border-slate-800">
          <div className="flex items-center justify-between text-xs font-semibold text-slate-800 dark:text-slate-200">
            <span className="flex items-center gap-1.5">
              <Sparkles className="w-3.5 h-3.5 text-[#E15B46]" />
              Distribusi Rasio Massa Komponen
            </span>
            <span className="font-mono text-slate-500 text-[11px]">
              {recipe.totalWeightG} gram
            </span>
          </div>

          <div className="w-full h-3 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden flex shadow-inner">
            <div
              style={{ width: `${shariPct}%` }}
              className="bg-amber-300 dark:bg-amber-400 transition-all"
              title={`Shari: ${recipe.shariWeightG}g (${shariPct}%)`}
            />
            <div
              style={{ width: `${toppingPct}%` }}
              className="bg-[#E15B46] dark:bg-[#FF7A66] transition-all"
              title={`Topping: ${recipe.toppingWeightG}g (${toppingPct}%)`}
            />
            {saucePct > 0 && (
              <div
                style={{ width: `${saucePct}%` }}
                className="bg-yellow-400 dark:bg-yellow-500 transition-all"
                title={`Saus: ${recipe.sauceWeightG}g (${saucePct}%)`}
              />
            )}
            {noriPct > 0 && (
              <div
                style={{ width: `${noriPct}%` }}
                className="bg-emerald-700 dark:bg-emerald-600 transition-all"
                title={`Nori: ${recipe.noriWeightG}g (${noriPct}%)`}
              />
            )}
          </div>

          <div className="flex flex-wrap items-center gap-4 text-[10px] text-slate-600 dark:text-slate-400 pt-1 font-mono">
            <span className="flex items-center gap-1">
              <span className="w-2.5 h-2.5 rounded-full bg-amber-400" />
              Shari ({shariPct}%)
            </span>
            <span className="flex items-center gap-1">
              <span className="w-2.5 h-2.5 rounded-full bg-[#E15B46]" />
              Topping ({toppingPct}%)
            </span>
            {saucePct > 0 && (
              <span className="flex items-center gap-1">
                <span className="w-2.5 h-2.5 rounded-full bg-yellow-400" />
                Saus ({saucePct}%)
              </span>
            )}
            {noriPct > 0 && (
              <span className="flex items-center gap-1">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-600" />
                Nori ({noriPct}%)
              </span>
            )}
          </div>
        </div>

        {/* Scientific Provenance Note */}
        <div className="p-3.5 rounded-xl bg-slate-100/80 dark:bg-slate-800/40 border border-slate-200 dark:border-slate-700/60 text-xs text-slate-600 dark:text-slate-400 space-y-1">
          <div className="flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-200">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
            <span>Standar Validitas Referensi:</span>
          </div>
          <p className="text-[11px] leading-relaxed">
            Resep kanonis ini divalidasi silang terhadap data komposisi resmi{" "}
            <strong>MEXT Japan Standard Tables (8th Ed)</strong> &amp;{" "}
            <strong>USDA FoodData Central SR Legacy</strong>. Nilai energi
            formula B2 merupakan estimasi deterministik bebas halusinasi AI.
          </p>
        </div>
      </ModalBody>

      {/* Footer */}
      <ModalFooter>
        <span className="text-[11px] text-slate-400 dark:text-slate-500 font-mono">
          Tekan ESC atau klik di luar untuk menutup
        </span>
        <Button
          variant="primary"
          size="sm"
          onClick={onClose}
          className="bg-[#E15B46] hover:bg-[#C74431] text-white"
        >
          Selesai &amp; Tutup
        </Button>
      </ModalFooter>
    </Modal>
  );
};
