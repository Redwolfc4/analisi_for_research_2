"use client";

import React, { useState } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { ViewHeader } from "@/components/layout/ViewHeader";
import {
  Database,
  Search,
  BookOpen,
  Award,
  Layers,
  TrendingUp,
  Info,
  MousePointerClick,
} from "lucide-react";
import { RecipeDetailModal } from "@/components/recipe/RecipeDetailModal";

import {
  SUSHI_RECIPES,
  PUBLIC10_CLASSES,
  RecipeRow,
  Public10Component,
} from "@/data/sushiRecipes";

const RECIPE_DATA: RecipeRow[] = SUSHI_RECIPES;



export const TrainDataView: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState<string>("ALL");
  const [activeDatasetTab, setActiveDatasetTab] = useState<"private11" | "public10">("private11");

  // Modal inspection state
  const [selectedRecipeForModal, setSelectedRecipeForModal] = useState<RecipeRow | null>(null);
  const [selectedPublic10ForModal, setSelectedPublic10ForModal] = useState<Public10Component | null>(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const handleOpenRecipeDetail = (r: RecipeRow) => {
    setSelectedRecipeForModal(r);
    setSelectedPublic10ForModal(null);
    setIsModalOpen(true);
  };

  const handleOpenPublic10Detail = (c: Public10Component) => {
    setSelectedRecipeForModal(null);
    setSelectedPublic10ForModal(c);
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
        title="Dataset & Resep Kanonis Gizi"
        subtitle="Eksplorasi hierarki dataset latih (Private11 & Public10) serta spesifikasi tabel resep dekonstruksi gizi terverifikasi."
        icon={Database}
        badge="Ground Truth Verified"
      />

      {/* Training Progression (E1 vs E2 Stage 2) */}
      <section className="space-y-4">
        <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <TrendingUp className="w-4 h-4 text-[#E15B46]" />
          Progresi Pelatihan Model & Transfer Learning
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {/* Stage 1: Public10 Baseline */}
          <Card>
            <CardHeader className="py-3 flex flex-row items-center justify-between">
              <div>
                <CardTitle>Stage 1: Pre-training (Public10)</CardTitle>
                <span className="text-[11px] text-slate-400">Baseline Komponen Publik</span>
              </div>
              <Badge variant="default" size="sm">
                E1 • 50 Epochs
              </Badge>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="grid grid-cols-3 gap-2 font-mono text-center">
                <div className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200/80 dark:border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">mAP@50</span>
                  <span className="text-lg font-bold text-slate-800 dark:text-slate-200">88.40%</span>
                </div>
                <div className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200/80 dark:border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Precision</span>
                  <span className="text-lg font-bold text-slate-800 dark:text-slate-200">85.2%</span>
                </div>
                <div className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200/80 dark:border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Recall</span>
                  <span className="text-lg font-bold text-slate-800 dark:text-slate-200">82.1%</span>
                </div>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                Pelatihan representasi fitur visual awal pada 10 komponen sushi dasar. 
                Memantapkan pemahaman model terhadap batas shari dan topping.
              </p>
            </CardContent>
          </Card>

          {/* Stage 2: Private11 Fine-Tuning */}
          <Card className="border-[#E15B46]/30 shadow-subtle dark:shadow-none">
            <CardHeader className="py-3 flex flex-row items-center justify-between bg-[#FFF1EE]/50 dark:bg-rose-950/20">
              <div>
                <CardTitle className="text-[#E15B46] dark:text-[#FF7A66]">
                  Stage 2: Transfer Learning (Private11)
                </CardTitle>
                <span className="text-[11px] text-slate-500">Fine-Tuning Restoran Real-World</span>
              </div>
              <Badge variant="success" size="sm">
                E2 • 58 Epochs
              </Badge>
            </CardHeader>
            <CardContent className="space-y-3">
              <div className="grid grid-cols-3 gap-2 font-mono text-center">
                <div className="p-2.5 rounded-xl bg-[#FFF1EE] dark:bg-rose-950/40 border border-[#FDBA74]/50 dark:border-rose-900/40">
                  <span className="text-[10px] text-[#E15B46] block font-sans font-semibold">mAP@50</span>
                  <span className="text-lg font-bold text-[#C74431] dark:text-[#FF7A66]">96.28%</span>
                </div>
                <div className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200/80 dark:border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Precision</span>
                  <span className="text-lg font-bold text-slate-800 dark:text-slate-200">94.7%</span>
                </div>
                <div className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200/80 dark:border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Recall</span>
                  <span className="text-lg font-bold text-slate-800 dark:text-slate-200">92.8%</span>
                </div>
              </div>
              <div className="flex items-center gap-1.5 text-xs text-emerald-600 dark:text-emerald-400 font-medium">
                <Award className="w-4 h-4 shrink-0" />
                <span>Peningkatan signifikan +7.88% mAP50 dengan bobot model optimal (best.pt).</span>
              </div>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* Dataset Classes Explorer Section */}
      <section className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <button
              onClick={() => setActiveDatasetTab("private11")}
              className={`px-4 py-2 rounded-xl text-xs font-semibold transition-all ${
                activeDatasetTab === "private11"
                  ? "bg-[#E15B46] text-white shadow-subtle"
                  : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200"
              }`}
            >
              Private11 (11 Kelas Hidangan Piring)
            </button>
            <button
              onClick={() => setActiveDatasetTab("public10")}
              className={`px-4 py-2 rounded-xl text-xs font-semibold transition-all ${
                activeDatasetTab === "public10"
                  ? "bg-[#E15B46] text-white shadow-subtle"
                  : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200"
              }`}
            >
              Public10 (10 Kelas Komponen Dasar)
            </button>
          </div>

          <span className="text-xs font-mono text-slate-400">
            {activeDatasetTab === "private11" ? "11 Target Output YOLOv8n" : "10 Komponen Dekonstruksi"}
          </span>
        </div>

        {activeDatasetTab === "private11" ? (
          <Card>
            <CardHeader className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="flex flex-col sm:flex-row sm:items-center gap-2">
                <div className="flex items-center gap-2">
                  <Layers className="w-4 h-4 text-[#E15B46]" />
                  <CardTitle>Spesifikasi Resep &amp; Dekonstruksi Porsi Kanonis (Private11)</CardTitle>
                </div>
                <span className="text-[11px] text-slate-500 dark:text-slate-400 font-normal hidden xl:inline-flex items-center gap-1 bg-slate-100 dark:bg-slate-800/80 px-2 py-0.5 rounded-full border border-slate-200/60 dark:border-slate-700/60">
                  <MousePointerClick className="w-3 h-3 text-[#E15B46]" />
                  Klik 2x baris / tombol Detail
                </span>
              </div>
              <div className="flex items-center gap-2">
                {/* Search Input */}
                <div className="relative">
                  <Search className="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
                  <input
                    type="text"
                    placeholder="Cari kelas sushi..."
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
                  <option value="ALL">Semua Kategori</option>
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
                    <th className="py-2.5 px-4 font-medium">Kelas Kanonis</th>
                    <th className="py-2.5 px-4 font-medium">Kategori</th>
                    <th className="py-2.5 px-4 font-medium">Shari (g)</th>
                    <th className="py-2.5 px-4 font-medium">Topping Utama</th>
                    <th className="py-2.5 px-4 font-medium">Nori (g)</th>
                    <th className="py-2.5 px-4 font-medium">Total Berat (g)</th>
                    <th className="py-2.5 px-4 font-medium text-right">B2 Energi</th>
                    <th className="py-2.5 px-4 font-medium text-right">Densitas B1</th>
                    <th className="py-2.5 px-4 font-medium text-center">Ground Truth FDC</th>
                    <th className="py-2.5 px-4 font-medium text-center">Aksi</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80">
                  {filteredRecipes.map((r) => (
                    <tr
                      key={r.classId}
                      onDoubleClick={() => handleOpenRecipeDetail(r)}
                      className="hover:bg-orange-50/50 dark:hover:bg-slate-800/50 transition-colors cursor-pointer group"
                      title="Klik 2x untuk melihat rincian spesifikasi resep"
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
                      </td>
                      <td className="py-3 px-4 font-mono text-right text-slate-600 dark:text-slate-300">
                        {r.b1DensityKcal100g.toFixed(1)} <span className="text-[10px] text-slate-400">kcal/100g</span>
                      </td>
                      <td className="py-3 px-4 text-center">
                        <span className="px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-[10px] font-mono text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                          {r.fdcIdTopping}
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
                          title="Lihat Detail Spesifikasi Resep"
                        >
                          <Info className="w-3.5 h-3.5" />
                          <span>Detail</span>
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        ) : (
          <Card>
            <CardHeader className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <Database className="w-4 h-4 text-[#E15B46]" />
                <CardTitle>Daftar Komponen Dasar &amp; Pre-training (Public10)</CardTitle>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-[11px] text-slate-500 dark:text-slate-400 font-normal hidden sm:inline-flex items-center gap-1 bg-slate-100 dark:bg-slate-800/80 px-2 py-0.5 rounded-full border border-slate-200/60 dark:border-slate-700/60">
                  <MousePointerClick className="w-3 h-3 text-[#E15B46]" />
                  Klik 2x baris / tombol Detail
                </span>
                <span className="text-xs font-mono text-slate-400">10 Kelas Anatomi</span>
              </div>
            </CardHeader>
            <CardContent className="p-0 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 dark:bg-slate-900/60 text-slate-500 border-b border-slate-200 dark:border-slate-800 font-mono">
                  <tr>
                    <th className="py-2.5 px-4 font-medium">Nama Komponen</th>
                    <th className="py-2.5 px-4 font-medium">Peran Anatomi</th>
                    <th className="py-2.5 px-4 font-medium">Nilai Energi Referensi</th>
                    <th className="py-2.5 px-4 font-medium">Sumber Ground Truth</th>
                    <th className="py-2.5 px-4 font-medium text-center">Aksi</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80">
                  {PUBLIC10_CLASSES.map((c) => (
                    <tr
                      key={c.name}
                      onDoubleClick={() => handleOpenPublic10Detail(c)}
                      className="hover:bg-orange-50/50 dark:hover:bg-slate-800/50 transition-colors cursor-pointer group"
                      title="Klik 2x untuk melihat rincian komponen"
                    >
                      <td className="py-3 px-4 font-mono font-medium text-slate-900 dark:text-slate-100 group-hover:text-[#E15B46] transition-colors">
                        {c.name}
                      </td>
                      <td className="py-3 px-4 text-slate-700 dark:text-slate-300">
                        {c.role}
                      </td>
                      <td className="py-3 px-4 font-mono font-semibold text-[#E15B46]">
                        {c.refKcal100g} kcal / 100g
                      </td>
                      <td className="py-3 px-4">
                        <span className="px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-[10px] font-mono text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                          {c.source}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-center">
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            handleOpenPublic10Detail(c);
                          }}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium text-[#E15B46] dark:text-[#FF7A66] bg-[#FFF1EE] dark:bg-rose-950/40 hover:bg-[#E15B46] hover:text-white dark:hover:bg-[#E15B46] dark:hover:text-white transition-all shadow-xs border border-[#FDBA74]/40 dark:border-rose-900/40 active:scale-95"
                          title="Lihat Detail Komponen"
                        >
                          <Info className="w-3.5 h-3.5" />
                          <span>Detail</span>
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        )}
      </section>

      {/* Scientific Citation Notice */}
      <section className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 text-xs text-slate-600 dark:text-slate-400 space-y-1.5 leading-relaxed">
        <div className="flex items-center gap-2 font-semibold text-slate-800 dark:text-slate-200">
          <BookOpen className="w-4 h-4 text-[#E15B46]" />
          <span>Kutipan & Provenans Standar Komposisi Makanan:</span>
        </div>
        <p>
          Data densitas gizi dan resep komponen disadur secara legal dari{" "}
          <strong className="text-slate-800 dark:text-slate-300">
            Ministry of Education, Culture, Sports, Science and Technology (MEXT Japan)
          </strong>{" "}
          Standard Tables of Food Composition in Japan (8th Revised Edition, 2020) serta{" "}
          <strong className="text-slate-800 dark:text-slate-300">
            U.S. Department of Agriculture (USDA) FoodData Central
          </strong>. Gramasi porsi mencerminkan standar piring sushi komersial (proksi asumsi resep terverifikasi).
        </p>
      </section>

      {/* Interactive Recipe / Component Detail Modal */}
      <RecipeDetailModal
        recipe={selectedRecipeForModal}
        publicComponent={selectedPublic10ForModal}
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
      />
    </div>
  );
};
