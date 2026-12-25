"use client";

import React, { useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { SiteHeader } from "@/components/layout/SiteHeader";
import { SiteFooter } from "@/components/layout/SiteFooter";
import { PageContainer } from "@/components/layout/PageContainer";
import { SectionHeading } from "@/components/editorial/SectionHeading";
import { BASE_ENERGY_NOTE, DATASET_SPLITS, SUSHI_CLASSES } from "@/content/dataset";
import {
  Cpu,
  ArrowRight,
  ShieldCheck,
  Search,
} from "lucide-react";

export default function DatasetModelPage() {
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("ALL");

  const filteredDishes = SUSHI_CLASSES.filter((item) => {
    const matchesSearch =
      item.canonicalClass.toLowerCase().includes(searchQuery.toLowerCase()) ||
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
            <Link href="/" className="hover:text-[#E15B46]">Home</Link>
            <span>/</span>
            <span className="text-[#E15B46] font-semibold">Dataset and model</span>
          </div>

          <SectionHeading
            badge="Dataset and model"
            title="Sushi dataset and YOLOv8n detector"
            description="The sushi classes, the reference portion of each class and the detector used by the app."
          />
        </div>

        {/* AI Model Architecture Section */}
        <section id="arsitektur" className="space-y-6 scroll-mt-24">
          <div className="flex items-center gap-2">
            <Cpu className="w-5 h-5 text-[#E15B46]" />
            <h3 className="text-xl font-bold text-slate-900 dark:text-white">
              YOLOv8n detector (E14)
            </h3>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3">
              <span className="font-mono text-xs font-bold text-[#E15B46]">BACKBONE</span>
              <h4 className="font-bold text-slate-900 dark:text-white text-base">
                Modified CSPDarknet53
              </h4>
              <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Extracts image features at several scales. The C2f modules keep the parameter count low.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3">
              <span className="font-mono text-xs font-bold text-[#E15B46]">NECK & HEAD</span>
              <h4 className="font-bold text-slate-900 dark:text-white text-base">
                PAN-FPN & Anchor-Free Head
              </h4>
              <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Combines features from top to bottom and from bottom to top. A separate head predicts the class and the bounding box.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3">
              <span className="font-mono text-xs font-bold text-[#E15B46]">SIZE AND DEVICE</span>
              <h4 className="font-bold text-slate-900 dark:text-white text-base">
                About 3 M parameters
              </h4>
              <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                About 3 million parameters. The model runs on a CUDA GPU when one is available and on the CPU otherwise.
              </p>
            </div>
          </div>
        </section>

        {/* Dataset Tabs Section */}
        <section id="dataset-content" className="space-y-6 scroll-mt-24">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <h3 className="text-base font-bold text-slate-900 dark:text-white">16 sushi classes</h3>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Train {DATASET_SPLITS.train.images} images, validation {DATASET_SPLITS.validation.images},
                test {DATASET_SPLITS.test.images}. Each photo shows the category, not the exact class.
              </p>
            </div>

              <div className="flex items-center gap-2">
                <div className="relative">
                  <Search className="w-3.5 h-3.5 absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
                  <input
                    type="text"
                    placeholder="Search sushi classes..."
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
                  <option value="ALL">All categories</option>
                  <option value="Nigiri">Nigiri</option>
                  <option value="Gunkan">Gunkan</option>
                  <option value="Maki">Maki</option>
                  <option value="Uramaki">Uramaki</option>
                  <option value="Inari">Inari</option>
                </select>
              </div>
          </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
              {filteredDishes.map((dish) => (
                <div
                  key={dish.classId}
                  className="rounded-2xl overflow-hidden bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none hover:border-[#E15B46]/40 transition-all flex flex-col justify-between group"
                >
                  <div className="relative h-44 w-full bg-slate-100 dark:bg-slate-900 overflow-hidden">
                    <Image
                      src={dish.imageSrc}
                      alt={dish.canonicalClass}
                      fill
                      sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 25vw"
                      className="object-cover group-hover:scale-105 transition-transform duration-500"
                    />
                    <div className="absolute top-2.5 left-2.5">
                      <span className="px-2 py-0.5 rounded-md text-[10px] font-mono font-medium bg-slate-950/80 text-white backdrop-blur-sm">
                        ID #{dish.classId}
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
                      <h4 className="font-mono font-bold text-slate-900 dark:text-white text-xs truncate" title={dish.canonicalClass}>
                        {dish.canonicalClass}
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
                      {dish.energyScope === "BASE_WITHOUT_TOPPING" && (
                        <p className="font-sans text-slate-500">{BASE_ENERGY_NOTE}</p>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
        </section>

        {/* Nutritional Data Provenance */}
        <section className="p-6 rounded-3xl bg-slate-100 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-2 text-xs text-slate-600 dark:text-slate-400">
          <div className="flex items-center gap-2 font-bold text-slate-900 dark:text-white text-sm">
            <ShieldCheck className="w-4 h-4 text-emerald-500" />
            <span>Source of the energy values</span>
          </div>
          <p className="leading-relaxed">
            The energy per 100 g comes from the food composition databases described by
            Fukagawa et al. (2022) and Watanabe and Kawai (2018). The portion weights are
            assumptions of this study, so the energy values are estimates for traceability,
            not measurements.
          </p>
        </section>

        {/* Bottom CTA */}
        <div className="p-8 rounded-3xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none flex flex-col sm:flex-row items-center justify-between gap-6">
          <div className="space-y-1 text-center sm:text-left">
            <h4 className="text-lg font-bold text-slate-900 dark:text-white">
              Try these classes in the studio
            </h4>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Upload a photo of a sushi plate and check what the model detects.
            </p>
          </div>

          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-semibold bg-[#E15B46] hover:bg-[#C74431] text-white shadow-subtle shrink-0"
          >
            <span>Open studio</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </PageContainer>

      <SiteFooter />
    </div>
  );
}
