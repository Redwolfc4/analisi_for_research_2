"use client";

import React, { useState } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { ViewHeader } from "@/components/layout/ViewHeader";
import {
  Database,
  Search,
  BookOpen,
  Layers,
  TrendingUp,
  Info,
  MousePointerClick,
} from "lucide-react";
import { RecipeDetailModal } from "@/components/recipe/RecipeDetailModal";

import {
  SUSHI_RECIPES,
  RecipeRow,
} from "@/data/sushiRecipes";

const RECIPE_DATA: RecipeRow[] = SUSHI_RECIPES;

const TRAINING_STEPS = [
  {
    title: "Step 1",
    epochs: 20,
    images: "2,444",
    description: "Starts from COCO weights. The synthetic gunkan images are left out.",
  },
  {
    title: "Step 2",
    epochs: 30,
    images: "2,664",
    description: "Continues from step 1 on the full training set.",
  },
  {
    title: "Step 3",
    epochs: 20,
    images: "2,664",
    description: "Continues from step 2 on the same images with a lower learning rate.",
  },
];



export const TrainDataView: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState<string>("ALL");

  // Modal inspection state
  const [selectedRecipeForModal, setSelectedRecipeForModal] = useState<RecipeRow | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const handleOpenRecipeDetail = (r: RecipeRow) => {
    setSelectedRecipeForModal(r);
    setIsModalOpen(true);
  };

  const filteredRecipes = RECIPE_DATA.filter((item) => {
    const matchesSearch =
      item.canonicalClass.toLowerCase().includes(searchQuery.toLowerCase()) ||
      item.toppingName.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory =
      selectedCategory === "ALL" || item.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  return (
    <div className="w-full space-y-6 sm:space-y-8 animate-fadeIn">
      {/* View Header */}
      <ViewHeader
        title="Dataset and recipes"
        subtitle="How the active model was trained, and the reference recipe of each class."
        icon={Database}
        badge="18 classes"
      />

      {/* Training steps */}
      <section className="space-y-4">
        <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-[#E15B46]" />
          Training steps of the active model
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          {TRAINING_STEPS.map((step) => (
            <Card key={step.title}>
              <CardHeader className="py-3 flex flex-row items-center justify-between">
                <CardTitle>{step.title}</CardTitle>
                <Badge variant="default" size="sm">
                  {step.epochs} epochs
                </Badge>
              </CardHeader>
              <CardContent className="space-y-2">
                <span className="text-lg font-bold font-mono text-slate-800 dark:text-slate-200 block">
                  {step.images} images
                </span>
                <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                  {step.description}
                </p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      {/* Dataset Classes Explorer Section */}
      <section className="space-y-4">
          <Card>
            <CardHeader className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="flex flex-col sm:flex-row sm:items-center gap-2">
                <div className="flex items-center gap-2">
                  <Layers className="w-4 h-4 text-[#E15B46]" />
                  <CardTitle>Reference recipes (18 classes)</CardTitle>
                </div>
                <span className="text-[11px] text-slate-500 dark:text-slate-400 font-normal hidden xl:inline-flex items-center gap-1 bg-slate-100 dark:bg-slate-800/80 px-2 py-0.5 rounded-full border border-slate-200/60 dark:border-slate-700/60">
                  <MousePointerClick className="w-3 h-3 text-[#E15B46]" />
                  Double-click a row or select Details
                </span>
              </div>
              <div className="flex items-center gap-2">
                {/* Search Input */}
                <div className="relative">
                  <Search className="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
                  <input
                    type="text"
                    placeholder="Search sushi classes..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="pl-8 pr-3 py-1 text-xs rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:border-[#E15B46]"
                  />
                </div>

                {/* Category Filter */}
                <select
                  value={selectedCategory}
                  onChange={(e) => setSelectedCategory(e.target.value)}
                  className="px-2 py-1 text-xs rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none"
                >
                  <option value="ALL">All categories</option>
                  <option value="Nigiri">Nigiri</option>
                  <option value="Gunkan">Gunkan</option>
                  <option value="Maki">Maki</option>
                  <option value="Uramaki">Uramaki</option>
                  <option value="Inari">Inari</option>
                </select>
              </div>
            </CardHeader>

            <CardContent className="p-0 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 dark:bg-slate-900/60 text-slate-500 border-b border-slate-200 dark:border-slate-800 font-mono">
                  <tr>
                    <th className="py-2.5 px-4 font-medium">ID</th>
                    <th className="py-2.5 px-4 font-medium">Class</th>
                    <th className="py-2.5 px-4 font-medium">Category</th>
                    <th className="py-2.5 px-4 font-medium">Rice (g)</th>
                    <th className="py-2.5 px-4 font-medium">Topping</th>
                    <th className="py-2.5 px-4 font-medium">Nori (g)</th>
                    <th className="py-2.5 px-4 font-medium">Total weight (g)</th>
                    <th className="py-2.5 px-4 font-medium text-right">B2 energy</th>
                    <th className="py-2.5 px-4 font-medium text-right">B1 density</th>
                    <th className="py-2.5 px-4 font-medium text-center">Topping reference</th>
                    <th className="py-2.5 px-4 font-medium text-center">Details</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80">
                  {filteredRecipes.map((r) => (
                    <tr
                      key={r.classId}
                      onDoubleClick={() => handleOpenRecipeDetail(r)}
                      className="hover:bg-orange-50/50 dark:hover:bg-slate-800/50 transition-colors cursor-pointer group"
                      title="Double-click to see the recipe"
                    >
                      <td className="py-3 px-4 font-mono text-slate-400">{r.classId}</td>
                      <td className="py-3 px-4 font-mono font-medium text-slate-900 dark:text-slate-100 group-hover:text-[#E15B46] transition-colors">
                        {r.canonicalClass}
                      </td>
                      <td className="py-3 px-4">
                        <span className="px-2 py-0.5 rounded-full text-[10px] font-medium bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
                          {r.category}
                        </span>
                      </td>
                      <td className="py-3 px-4 font-mono text-slate-600 dark:text-slate-300">
                        {r.shariWeightG}g
                      </td>
                      <td className="py-3 px-4">
                        <div className="font-medium text-slate-800 dark:text-slate-200">
                          {r.toppingName}
                        </div>
                        <div className="text-[10px] text-slate-400 font-mono">
                          {r.toppingWeightG}g
                          {r.sauceName && ` + ${r.sauceName} (${r.sauceWeightG}g)`}
                        </div>
                      </td>
                      <td className="py-3 px-4 font-mono text-slate-600 dark:text-slate-300">
                        {r.noriWeightG}g
                      </td>
                      <td className="py-3 px-4 font-mono font-semibold text-slate-800 dark:text-slate-200">
                        {r.totalWeightG}g
                      </td>
                      <td className="py-3 px-4 font-mono font-bold text-right text-[#E15B46]">
                        {r.b2Kcal.toFixed(1)} kcal
                        {r.energyScope === "BASE_WITHOUT_TOPPING" && (
                          <span className="block text-[10px] font-sans font-normal text-slate-500">
                            base only
                          </span>
                        )}
                      </td>
                      <td className="py-3 px-4 font-mono text-right text-slate-600 dark:text-slate-300">
                        {r.b1DensityKcal100g.toFixed(1)} <span className="text-[10px] text-slate-400">kcal/100g</span>
                      </td>
                      <td className="py-3 px-4 text-center">
                        <span className="px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-[10px] font-mono text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                          {r.refIdTopping}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-center">
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            handleOpenRecipeDetail(r);
                          }}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium text-[#E15B46] dark:text-[#FF7A66] bg-[#FFF1EE] dark:bg-rose-950/40 hover:bg-[#E15B46] hover:text-white dark:hover:bg-[#E15B46] dark:hover:text-white transition-all shadow-xs border border-[#FDBA74]/40 dark:border-rose-900/40 active:scale-95"
                          title="Show recipe details"
                        >
                          <Info className="w-3.5 h-3.5" />
                          <span>Details</span>
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
      </section>

      {/* Scientific Citation Notice */}
      <section className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 text-xs text-slate-600 dark:text-slate-400 space-y-1.5 leading-relaxed">
        <div className="flex items-center gap-2 font-semibold text-slate-800 dark:text-slate-200">
          <BookOpen className="w-4 h-4 text-[#E15B46]" />
          <span>Sources of the energy values</span>
        </div>
        <p>
          The energy per 100 g comes from the U.S. food composition database described by
          Fukagawa et al. (2022) and the Japanese food composition tables described by
          Watanabe and Kawai (2018). The portion weights are assumptions of this study. They
          were not weighed.
        </p>
      </section>

      {/* Interactive Recipe / Component Detail Modal */}
      <RecipeDetailModal
        recipe={selectedRecipeForModal}
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
      />
    </div>
  );
};
