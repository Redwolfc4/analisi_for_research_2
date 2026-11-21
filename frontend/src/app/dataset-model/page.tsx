"use client";

import React, { useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { SiteHeader } from "@/components/layout/SiteHeader";
import { SiteFooter } from "@/components/layout/SiteFooter";
import { PageContainer } from "@/components/layout/PageContainer";
import { SectionHeading } from "@/components/editorial/SectionHeading";
import { PRIVATE11_CLASSES, PUBLIC10_COMPONENTS } from "@/content/dataset";
import {
  Cpu,
  ArrowRight,
  ShieldCheck,
  Search,
} from "lucide-react";

export default function DatasetModelPage() {
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("ALL");
  const [activeTab, setActiveTab] = useState<"private11" | "public10">("private11");

  const filteredDishes = PRIVATE11_CLASSES.filter((item) => {
    const matchesSearch =
      item.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      item.toppingName.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory =
      selectedCategory === "ALL" || item.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#060913] text-slate-800 dark:text-slate-100 transition-colors font-sans antialiased">
      <SiteHeader />

      <PageContainer>
        {/* Header Breadcrumb & Title */}
        <div className="space-y-4">
          <div className="flex items-center gap-2 text-xs font-mono text-slate-500">
            <Link href="/" className="hover:text-[#E15B46]">Beranda</Link>
            <span>/</span>
            <span className="text-[#E15B46] font-semibold">Dataset & Model AI</span>
          </div>

          <SectionHeading
            badge="Dataset & Neural Architecture"
            title="Eksplorasi Dataset Piring Restoran & Arsitektur YOLOv8n"
            description="Pelajari susunan ontologi kelas hidangan piring komersial, data referensi gramasi kanonis, serta spesifikasi teknis arsitektur model deteksi dua tahap."
          />
        </div>

        {/* AI Model Architecture Section */}
        <section id="arsitektur" className="space-y-6 scroll-mt-24">
          <div className="flex items-center gap-2">
            <Cpu className="w-5 h-5 text-[#E15B46]" />
            <h3 className="text-xl font-bold text-slate-900 dark:text-white">
              Spesifikasi Arsitektur YOLOv8n E2
            </h3>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3">
              <span className="font-mono text-xs font-bold text-[#E15B46]">BACKBONE</span>
              <h4 className="font-bold text-slate-900 dark:text-white text-base">
                Modified CSPDarknet53
              </h4>
              <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Mengekstraksi representasi fitur visual multi-skala dengan efisiensi parameter tinggi. Menggunakan modul C2f untuk meningkatkan propagasi gradien.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3">
              <span className="font-mono text-xs font-bold text-[#E15B46]">NECK & HEAD</span>
              <h4 className="font-bold text-slate-900 dark:text-white text-base">
                PAN-FPN & Anchor-Free Head
              </h4>
              <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Fusi piramida fitur dua arah (top-down dan bottom-up) dengan kepala deteksi terpisah untuk klasifikasi dan regresi bounding box (IoU loss).
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3">
              <span className="font-mono text-xs font-bold text-[#E15B46]">PARAMETER & DEVICE</span>
              <h4 className="font-bold text-slate-900 dark:text-white text-base">
                3.2M Params • CUDA FP16
              </h4>
              <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Dioptimalkan untuk inferensi waktu-nyata berkecepatan 6.94 ms pada kartu grafis NVIDIA RTX, siap untuk jalur konveyor restoran berkecepatan tinggi.
              </p>
            </div>
          </div>
        </section>

        {/* Dataset Tabs Section */}
        <section id="dataset-content" className="space-y-6 scroll-mt-24">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setActiveTab("private11")}
                className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-semibold transition-all ${
                  activeTab === "private11"
                    ? "bg-[#E15B46] text-white shadow-subtle"
                    : "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300"
                }`}
              >
                Private11 (11 Kelas Piring Komersial)
              </button>

              <button
                type="button"
                onClick={() => setActiveTab("public10")}
                className={`px-4 py-2 rounded-xl text-xs sm:text-sm font-semibold transition-all ${
                  activeTab === "public10"
                    ? "bg-[#E15B46] text-white shadow-subtle"
                    : "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300"
                }`}
              >
                Public10 (10 Kelas Komponen Dasar)
              </button>
            </div>

            {activeTab === "private11" && (
              <div className="flex items-center gap-2">
                <div className="relative">
                  <Search className="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
                  <input
                    type="text"
                    placeholder="Cari kelas sushi..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    className="pl-8 pr-3 py-1.5 text-xs rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:border-[#E15B46]"
                  />
                </div>

                <select
                  value={selectedCategory}
                  onChange={(e) => setSelectedCategory(e.target.value)}
                  className="px-2.5 py-1.5 text-xs rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none"
                >
                  <option value="ALL">Semua Kategori</option>
                  <option value="Nigiri">Nigiri</option>
                  <option value="Gunkan">Gunkan</option>
                  <option value="Maki">Maki</option>
                  <option value="Uramaki">Uramaki</option>
                  <option value="Inari">Inari</option>
                </select>
              </div>
            )}
          </div>

          {/* Tab 1: Private11 Photography & Recipe Cards */}
          {activeTab === "private11" ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
              {filteredDishes.map((dish) => (
                <div
                  key={dish.id}
                  className="rounded-2xl overflow-hidden bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none hover:border-[#E15B46]/40 transition-all flex flex-col justify-between group"
                >
                  <div className="relative h-44 w-full bg-slate-100 dark:bg-slate-900 overflow-hidden">
                    <Image
                      src={dish.imageSrc}
                      alt={dish.name}
                      fill
                      sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 25vw"
                      className="object-cover group-hover:scale-105 transition-transform duration-500"
                    />
                    <div className="absolute top-2.5 left-2.5">
                      <span className="px-2 py-0.5 rounded-md text-[10px] font-mono font-medium bg-slate-950/80 text-white backdrop-blur-sm">
                        ID #{dish.id}
                      </span>
                    </div>
                    <div className="absolute bottom-2.5 right-2.5">
                      <span className="px-2 py-0.5 rounded-md text-[10px] font-mono font-medium bg-[#E15B46] text-white">
                        {dish.category}
                      </span>
                    </div>
                  </div>

                  <div className="p-4 space-y-3 flex-1 flex flex-col justify-between">
                    <div>
                      <h4 className="font-mono font-bold text-slate-900 dark:text-white text-xs truncate" title={dish.name}>
                        {dish.name}
                      </h4>
                      <p className="text-[11px] text-slate-500 dark:text-slate-400 line-clamp-1 mt-0.5">
                        {dish.toppingName}
                      </p>
                    </div>

                    <div className="pt-2 border-t border-slate-100 dark:border-slate-800/80 text-[11px] font-mono space-y-1">
                      <div className="flex justify-between text-slate-500">
                        <span>Shari: {dish.shariWeightG}g</span>
                        <span>Topping: {dish.toppingWeightG}g</span>
                      </div>
                      <div className="flex justify-between pt-1 font-bold">
                        <span className="text-slate-700 dark:text-slate-300">Total: {dish.totalWeightG}g</span>
                        <span className="text-[#E15B46]">{dish.b2Kcal.toFixed(1)} kcal</span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            /* Tab 2: Public10 Components Table */
            <div className="rounded-2xl border border-slate-200/90 dark:border-slate-800 bg-white dark:bg-[#0f172a] overflow-hidden shadow-subtle dark:shadow-none">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 dark:bg-slate-900/60 text-slate-500 border-b border-slate-200 dark:border-slate-800 font-mono">
                  <tr>
                    <th className="py-3 px-4 font-medium">Nama Komponen</th>
                    <th className="py-3 px-4 font-medium">Peran Anatomi</th>
                    <th className="py-3 px-4 font-medium">Densitas Kalori</th>
                    <th className="py-3 px-4 font-medium">Rujukan Ground Truth</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                  {PUBLIC10_COMPONENTS.map((comp) => (
                    <tr key={comp.name} className="hover:bg-slate-50/60 dark:hover:bg-slate-800/40">
                      <td className="py-3 px-4 font-mono font-bold text-slate-900 dark:text-white">
                        {comp.name}
                      </td>
                      <td className="py-3 px-4 text-slate-600 dark:text-slate-300">
                        {comp.role}
                      </td>
                      <td className="py-3 px-4 font-mono font-bold text-[#E15B46]">
                        {comp.energyDensity100g} kcal / 100g
                      </td>
                      <td className="py-3 px-4 font-mono text-slate-500">
                        {comp.source}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        {/* Nutritional Data Provenance */}
        <section className="p-6 rounded-3xl bg-slate-100 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-2 text-xs text-slate-600 dark:text-slate-400">
          <div className="flex items-center gap-2 font-bold text-slate-900 dark:text-white text-sm">
            <ShieldCheck className="w-4 h-4 text-emerald-500" />
            <span>Provenans Data Resmi Terverifikasi</span>
          </div>
          <p className="leading-relaxed">
            Seluruh data komposisi nutrisi di atas disadur secara resmi dari basis data Kementerian Pendidikan, Kebudayaan, Olahraga, Sains dan Teknologi Jepang (<strong>MEXT Japan 2020</strong>) serta Departemen Pertanian Amerika Serikat (<strong>USDA FoodData Central</strong>). Kami tidak mengarang atau memanipulasi angka densitas kalori.
          </p>
        </section>

        {/* Bottom CTA */}
        <div className="p-8 rounded-3xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none flex flex-col sm:flex-row items-center justify-between gap-6">
          <div className="space-y-1 text-center sm:text-left">
            <h4 className="text-lg font-bold text-slate-900 dark:text-white">
              Coba Deteksi Kelas-Kelas Ini di Studio
            </h4>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Unggah piring sushi Anda dan amati bagaimana YOLOv8n memprediksi kelas-kelas tersebut.
            </p>
          </div>

          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-semibold bg-[#E15B46] hover:bg-[#C74431] text-white shadow-subtle shrink-0"
          >
            <span>Uji Sekarang</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </PageContainer>

      <SiteFooter />
    </div>
  );
}
