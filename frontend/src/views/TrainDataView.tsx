"use client";

import React, { useState } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import {
  Database,
  Search,
  BookOpen,
  Award,
  Layers,
  TrendingUp,
} from "lucide-react";

interface RecipeRow {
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

const RECIPE_DATA: RecipeRow[] = [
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
    toppingName: "Surimi imitation crab",
    toppingWeightG: 13.0,
    noriWeightG: 1.0,
    totalWeightG: 34.0,
    b2Kcal: 41.32,
    b1DensityKcal100g: 121.53,
    b0Kcal: 42.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:174203",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 5,
    canonicalClass: "kani_salad_inari",
    category: "Inari",
    shariWeightG: 24.0,
    toppingName: "Inari fried pouch + Surimi",
    toppingWeightG: 24.0,
    noriWeightG: 0.0,
    sauceName: "Mayonnaise regular",
    sauceWeightG: 4.0,
    totalWeightG: 52.0,
    b2Kcal: 109.2,
    b1DensityKcal100g: 210.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:172451",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 6,
    canonicalClass: "kappa_maki",
    category: "Maki",
    shariWeightG: 12.0,
    toppingName: "Cucumber with peel raw",
    toppingWeightG: 5.0,
    noriWeightG: 1.0,
    totalWeightG: 18.0,
    b2Kcal: 19.32,
    b1DensityKcal100g: 107.33,
    b0Kcal: 18.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:168409",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 7,
    canonicalClass: "tamago_kani_uramaki",
    category: "Uramaki",
    shariWeightG: 18.0,
    toppingName: "Tamago omelet + Surimi",
    toppingWeightG: 11.0,
    noriWeightG: 1.0,
    totalWeightG: 30.0,
    b2Kcal: 40.36,
    b1DensityKcal100g: 134.53,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:172185",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 8,
    canonicalClass: "tamago_maki",
    category: "Maki",
    shariWeightG: 12.0,
    toppingName: "Egg omelet cooked",
    toppingWeightG: 6.0,
    noriWeightG: 1.0,
    totalWeightG: 19.0,
    b2Kcal: 27.81,
    b1DensityKcal100g: 146.37,
    b0Kcal: 26.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:172185",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 9,
    canonicalClass: "tamago_nigiri",
    category: "Nigiri",
    shariWeightG: 20.0,
    toppingName: "Egg omelet cooked",
    toppingWeightG: 17.0,
    noriWeightG: 1.0,
    totalWeightG: 38.0,
    b2Kcal: 55.15,
    b1DensityKcal100g: 145.13,
    b0Kcal: 52.0,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:172185",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
  {
    classId: 10,
    canonicalClass: "tobiko_gunkan",
    category: "Gunkan",
    shariWeightG: 19.0,
    toppingName: "Fish roe (tobiko) raw",
    toppingWeightG: 15.0,
    noriWeightG: 2.0,
    totalWeightG: 36.0,
    b2Kcal: 52.09,
    b1DensityKcal100g: 144.69,
    fdcIdShari: "FDC:168930",
    fdcIdTopping: "FDC:175132",
    validityStatus: "RECIPE_DERIVED_PROXY",
  },
];

const PUBLIC10_CLASSES = [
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

export const TrainDataView: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState<string>("ALL");
  const [activeDatasetTab, setActiveDatasetTab] = useState<"private11" | "public10">("private11");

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
      <div className="space-y-2">
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="outline" size="sm">
            Research Dataset Reference
          </Badge>
          <Badge variant="success" size="sm">
            Ground Truth Verified
          </Badge>
        </div>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-slate-900 dark:text-white">
          Dataset & Resep Kanonis Gizi
        </h1>
        <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 max-w-3xl leading-relaxed">
          Eksplorasi hierarki dataset latih (Private11 & Public10) serta tabel spesifikasi resep 
          dekonstruksi gizi berbasis basis data terverifikasi{" "}
          <strong className="text-slate-900 dark:text-white">MEXT Japan 2020</strong> dan{" "}
          <strong className="text-slate-900 dark:text-white">USDA FoodData Central</strong>.
        </p>
      </div>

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
            <CardHeader className="py-3 flex flex-row items-center justify-between">
              <div className="flex items-center gap-2">
                <Layers className="w-4 h-4 text-[#E15B46]" />
                <CardTitle>Spesifikasi Resep & Dekonstruksi Porsi Kanonis (Private11)</CardTitle>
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
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80">
                  {filteredRecipes.map((r) => (
                    <tr
                      key={r.classId}
                      className="hover:bg-slate-50/80 dark:hover:bg-slate-800/40 transition-colors"
                    >
                      <td className="py-3 px-4 font-mono text-slate-400">{r.classId}</td>
                      <td className="py-3 px-4 font-mono font-medium text-slate-900 dark:text-slate-100">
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
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardContent>
          </Card>
        ) : (
          <Card>
            <CardHeader className="py-3 flex flex-row items-center justify-between">
              <div className="flex items-center gap-2">
                <Database className="w-4 h-4 text-[#E15B46]" />
                <CardTitle>Daftar Komponen Dasar & Pre-training (Public10)</CardTitle>
              </div>
              <span className="text-xs font-mono text-slate-400">10 Kelas Anatomi</span>
            </CardHeader>
            <CardContent className="p-0 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 dark:bg-slate-900/60 text-slate-500 border-b border-slate-200 dark:border-slate-800 font-mono">
                  <tr>
                    <th className="py-2.5 px-4 font-medium">Nama Komponen</th>
                    <th className="py-2.5 px-4 font-medium">Peran Anatomi</th>
                    <th className="py-2.5 px-4 font-medium">Nilai Energi Referensi</th>
                    <th className="py-2.5 px-4 font-medium">Sumber Ground Truth</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800/80">
                  {PUBLIC10_CLASSES.map((c) => (
                    <tr
                      key={c.name}
                      className="hover:bg-slate-50/80 dark:hover:bg-slate-800/40 transition-colors"
                    >
                      <td className="py-3 px-4 font-mono font-medium text-slate-900 dark:text-slate-100">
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
    </div>
  );
};
