"use client";

import React, { useState } from "react";
import Image from "next/image";
import { SectionHeading } from "@/components/editorial/SectionHeading";
import { SUSHI_CLASSES } from "@/content/dataset";

export const DatasetGallery: React.FC = () => {
  const [activeCategory, setActiveCategory] = useState<string>("ALL");

  const categories = ["ALL", "Nigiri", "Gunkan", "Maki", "Uramaki", "Inari"];

  const filteredItems = SUSHI_CLASSES.filter(
    (item) => activeCategory === "ALL" || item.category === activeCategory
  );

  return (
    <section id="dataset-gallery" className="space-y-10 scroll-mt-24">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <SectionHeading
          badge="Sushi classes"
          title="The 18 classes in the app"
          description="Each photo shows the category, not the exact class. Any gunkan belongs to one class because the topping varies."
        />

        {/* Filter Tabs */}
        <div className="flex flex-wrap items-center gap-1.5 p-1 rounded-2xl bg-slate-100 dark:bg-slate-900 border border-slate-200 dark:border-slate-800 self-start md:self-auto">
          {categories.map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setActiveCategory(cat)}
              className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-all ${
                activeCategory === cat
                  ? "bg-white dark:bg-[#0f172a] text-[#E15B46] dark:text-[#FF7A66] shadow-subtle"
                  : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      {/* Grid of Dishes */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
        {filteredItems.map((item) => (
          <div
            key={item.classId}
            className="rounded-2xl overflow-hidden bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none hover:border-[#E15B46]/40 transition-all group flex flex-col justify-between"
          >
            <div className="relative h-44 w-full bg-slate-100 dark:bg-slate-900 overflow-hidden">
              <Image
                src={item.imageSrc}
                alt={item.canonicalClass}
                fill
                sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 25vw"
                className="object-cover group-hover:scale-105 transition-transform duration-500"
              />
              <div className="absolute top-2.5 left-2.5">
                <span className="px-2 py-0.5 rounded-md text-[10px] font-mono font-medium bg-slate-950/80 text-white backdrop-blur-sm">
                  #{item.classId} {item.category}
                </span>
              </div>
            </div>

            <div className="p-4 space-y-3 flex-1 flex flex-col justify-between">
              <div>
                <h4 className="font-mono font-bold text-slate-900 dark:text-white text-xs truncate" title={item.canonicalClass}>
                  {item.canonicalClass}
                </h4>
                <p className="text-[11px] text-slate-500 dark:text-slate-400 line-clamp-1 mt-0.5">
                  {item.toppingName}
                </p>
              </div>

              <div className="pt-2 border-t border-slate-100 dark:border-slate-800/80 flex items-center justify-between text-xs font-mono">
                <span className="text-slate-500">{item.totalWeightG}g</span>
                <span className="font-bold text-[#E15B46]">
                  {item.b2Kcal.toFixed(1)} kcal
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
};

