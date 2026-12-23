"use client";

import React from "react";
import { RecipeRow } from "@/data/sushiRecipes";
import { BASE_ENERGY_NOTE } from "@/content/dataset";
import {
  Modal,
  ModalHeader,
  ModalTitle,
  ModalBody,
  ModalFooter,
} from "@/components/ui/Modal";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import {
  Scale,
  Flame,
  Layers,
  Sparkles,
  CheckCircle2,
} from "lucide-react";

export interface RecipeDetailModalProps {
  recipe: RecipeRow | null;
  isOpen: boolean;
  onClose: () => void;
}

const CATEGORY_FALLBACK_IMAGES: Record<string, string> = {
  Nigiri: "/images/gallery/nigiri-assortment.jpg",
  Gunkan: "/images/gallery/gunkan-inari.jpg",
  Maki: "/images/gallery/maki-platter.jpg",
  Uramaki: "/images/gallery/uramaki-rolls.jpg",
  Inari: "/images/gallery/gunkan-inari.jpg",
  Component: "/images/gallery/commercial-plate.jpg",
};

export const RecipeDetailModal: React.FC<RecipeDetailModalProps> = ({
  recipe,
  isOpen,
  onClose,
}) => {
  if (!isOpen || !recipe) return null;

  const recipeImageSrc =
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
                Weights:{" "}
                <strong className="text-emerald-600 dark:text-emerald-400 font-mono">
                  assumed, not weighed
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
                Example photo of the category
              </span>
              <span className="text-[11px] font-mono bg-white/20 backdrop-blur-xs px-2.5 py-0.5 rounded-full text-slate-100 border border-white/20">
                Reference portion: {recipe.totalWeightG}g
              </span>
            </div>
          </div>
        </div>
        {/* Tri-Baseline Energy Metrics Summary */}
        <div className="space-y-2.5">
          <h4 className="text-xs font-semibold text-slate-700 dark:text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
            <Flame className="w-4 h-4 text-[#E15B46]" />
            Energy estimates (B1 and B2)
          </h4>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 font-mono">
            {/* Baseline B2 (Utama) */}
            <div className="p-3.5 rounded-xl bg-[#FFF1EE]/70 dark:bg-rose-950/30 border border-[#FDBA74]/50 dark:border-rose-900/50 space-y-1">
              <div className="flex items-center justify-between text-[11px]">
                <span className="font-semibold text-[#E15B46] dark:text-[#FF7A66]">
                  B2 (components)
                </span>
                <Badge variant="warning" size="sm">
                  Default
                </Badge>
              </div>
              <div className="text-xl font-extrabold text-[#E15B46] dark:text-[#FF7A66]">
                {recipe.b2Kcal.toFixed(1)}{" "}
                <span className="text-xs font-normal">kcal</span>
              </div>
              <p className="text-[10px] text-slate-500 dark:text-slate-400 font-sans leading-tight">
                Sum of rice, topping, nori and sauce.
              </p>
            </div>

            {/* Baseline B1 */}
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-[11px] text-slate-500 dark:text-slate-400 font-semibold block">
                B1 (energy density)
              </span>
              <div className="text-lg font-bold text-slate-800 dark:text-slate-200">
                {recipe.b1DensityKcal100g.toFixed(1)}{" "}
                <span className="text-xs font-normal">kcal/100g</span>
              </div>
              <p className="text-[10px] text-slate-500 dark:text-slate-400 font-sans leading-tight">
                Energy per 100 g of the portion.
              </p>
            </div>

          </div>
          {recipe.energyScope === "BASE_WITHOUT_TOPPING" && (
            <p className="text-xs text-amber-700 dark:text-amber-400">
              {BASE_ENERGY_NOTE} A gunkan can carry any topping, so the class does not say which one it is.
            </p>
          )}
        </div>

        {/* Component Breakdown Table */}
        <div className="space-y-2.5">
          <h4 className="text-xs font-semibold text-slate-700 dark:text-slate-300 uppercase tracking-wider flex items-center gap-1.5">
            <Scale className="w-4 h-4 text-[#E15B46]" />
            Portion and components
          </h4>

          <div className="border border-slate-200 dark:border-slate-800 rounded-xl overflow-hidden">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 dark:bg-slate-950/80 text-slate-500 border-b border-slate-200 dark:border-slate-800 font-mono">
                <tr>
                  <th className="py-2.5 px-3.5">Component</th>
                  <th className="py-2.5 px-3.5">Description</th>
                  <th className="py-2.5 px-3.5 text-right">Weight (g)</th>
                  <th className="py-2.5 px-3.5 text-center">Reference</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                {/* Shari */}
                <tr>
                  <td className="py-2.5 px-3.5 font-semibold text-slate-800 dark:text-slate-200">
                    Rice (shari)
                  </td>
                  <td className="py-2.5 px-3.5 text-slate-600 dark:text-slate-400">
                    Cooked sushi rice
                  </td>
                  <td className="py-2.5 px-3.5 font-mono text-right font-medium text-slate-800 dark:text-slate-200">
                    {recipe.shariWeightG}g
                  </td>
                  <td className="py-2.5 px-3.5 text-center font-mono text-[11px] text-slate-500">
                    {recipe.refIdShari}
                  </td>
                </tr>

                {/* Topping */}
                <tr>
                  <td className="py-2.5 px-3.5 font-semibold text-slate-800 dark:text-slate-200">
                    Topping
                  </td>
                  <td className="py-2.5 px-3.5 text-slate-600 dark:text-slate-400">
                    {recipe.toppingName}
                  </td>
                  <td className="py-2.5 px-3.5 font-mono text-right font-medium text-slate-800 dark:text-slate-200">
                    {recipe.toppingWeightG}g
                  </td>
                  <td className="py-2.5 px-3.5 text-center font-mono text-[11px] text-slate-500">
                    {recipe.refIdTopping}
                  </td>
                </tr>

                {/* Sauce if present */}
                {recipe.sauceName && (
                  <tr>
                    <td className="py-2.5 px-3.5 font-semibold text-slate-800 dark:text-slate-200">
                      Sauce
                    </td>
                    <td className="py-2.5 px-3.5 text-slate-600 dark:text-slate-400">
                      {recipe.sauceName}
                    </td>
                    <td className="py-2.5 px-3.5 font-mono text-right font-medium text-slate-800 dark:text-slate-200">
                      {recipe.sauceWeightG}g
                    </td>
                    <td className="py-2.5 px-3.5 text-center font-mono text-[11px] text-slate-500">
                      {recipe.refIdSauce}
                    </td>
                  </tr>
                )}

                {/* Nori */}
                <tr>
                  <td className="py-2.5 px-3.5 font-semibold text-slate-800 dark:text-slate-200">
                    Nori
                  </td>
                  <td className="py-2.5 px-3.5 text-slate-600 dark:text-slate-400">
                    {recipe.noriWeightG > 0
                      ? "Roasted nori sheet"
                      : "No nori"}
                  </td>
                  <td className="py-2.5 px-3.5 font-mono text-right font-medium text-slate-800 dark:text-slate-200">
                    {recipe.noriWeightG}g
                  </td>
                  <td className="py-2.5 px-3.5 text-center font-mono text-[11px] text-slate-500">
                    {recipe.refIdNori}
                  </td>
                </tr>

                {/* Total Weight Summary */}
                <tr className="bg-slate-50/80 dark:bg-slate-950/60 font-semibold border-t-2 border-slate-200 dark:border-slate-800">
                  <td
                    colSpan={2}
                    className="py-2.5 px-3.5 text-slate-900 dark:text-white"
                  >
                    Total reference weight
                  </td>
                  <td className="py-2.5 px-3.5 font-mono text-right text-sm text-[#E15B46]">
                    {recipe.totalWeightG}g
                  </td>
                  <td className="py-2.5 px-3.5 text-center text-[10px] font-sans text-slate-400">
                    100% of the portion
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
              Share of the portion weight
            </span>
            <span className="font-mono text-slate-500 text-[11px]">
              {recipe.totalWeightG} gram
            </span>
          </div>

          <div className="w-full h-3 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden flex shadow-inner">
            <div
              style={{ width: `${shariPct}%` }}
              className="bg-amber-300 dark:bg-amber-400 transition-all"
              title={`Rice: ${recipe.shariWeightG}g (${shariPct}%)`}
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
                title={`Sauce: ${recipe.sauceWeightG}g (${saucePct}%)`}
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
              Rice ({shariPct}%)
            </span>
            <span className="flex items-center gap-1">
              <span className="w-2.5 h-2.5 rounded-full bg-[#E15B46]" />
              Topping ({toppingPct}%)
            </span>
            {saucePct > 0 && (
              <span className="flex items-center gap-1">
                <span className="w-2.5 h-2.5 rounded-full bg-yellow-400" />
                Sauce ({saucePct}%)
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
            <span>About these values</span>
          </div>
          <p className="text-[11px] leading-relaxed">
            The energy per 100 g comes from the databases described by{" "}
            <strong>Fukagawa et al. (2022)</strong> &amp;{" "}
            <strong>Watanabe and Kawai (2018)</strong>. The portion weights are assumptions of this study and were not weighed.
          </p>
        </div>
      </ModalBody>

      {/* Footer */}
      <ModalFooter>
        <span className="text-[11px] text-slate-400 dark:text-slate-500 font-mono">
          Press Esc or click outside to close
        </span>
        <Button
          variant="primary"
          size="sm"
          onClick={onClose}
          className="bg-[#E15B46] hover:bg-[#C74431] text-white"
        >
          Close
        </Button>
      </ModalFooter>
    </Modal>
  );
};
