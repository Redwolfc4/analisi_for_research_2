"use client";

import React from "react";
import { Upload, Eye, Layers, Scale, Flame, ArrowRight } from "lucide-react";
import { SectionHeading } from "@/components/editorial/SectionHeading";

export const HowItWorksSection: React.FC = () => {
  const steps = [
    {
      num: "01",
      icon: Upload,
      title: "Unggah Foto Piring",
      desc: "Ambil foto piring sushi komersial dari sudut 45–60° dalam format JPG, PNG, atau WebP (hingga 15 MB).",
    },
    {
      num: "02",
      icon: Eye,
      title: "Deteksi Objek YOLOv8n",
      desc: "Model mendeteksi koordinat bounding box setiap potong sushi dalam latensi inferensi 6.94 ms.",
    },
    {
      num: "03",
      icon: Layers,
      title: "Supresi Hierarkis",
      desc: "Algoritma containment ratio (0.40) menekan komponen pembungkus nori agar kalorinya tidak digandakan.",
    },
    {
      num: "04",
      icon: Scale,
      title: "Dekonstruksi Porsi",
      desc: "Sistem memecah hidangan menjadi gramasi komponen penyusun (shari, topping, nori, dan saus).",
    },
    {
      num: "05",
      icon: Flame,
      title: "Estimasi Kalori Deterministik",
      desc: "Menghitung energi berdasarkan standar nutrisi terverifikasi MEXT Japan & USDA FoodData Central.",
    },
  ];

  return (
    <section id="how-it-works" className="space-y-10 scroll-mt-24">
      <SectionHeading
        badge="Alur Kerja Sistem"
        title="Proses Transparan dari Piksel Menuju Komposisi Gizi"
        description="Sistem tidak sekadar menebak kalori secara acak, melainkan melalui lima tahapan komputasi visi dan pemetaan resep deterministik yang dapat diaudit."
      />

      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4">
        {steps.map((s, idx) => {
          const Icon = s.icon;
          return (
            <div
              key={s.num}
              className="relative p-5 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-3 transition-all hover:border-[#E15B46]/40 group"
            >
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs font-bold text-slate-400 group-hover:text-[#E15B46] transition-colors">
                  {s.num}
                </span>
                <div className="p-2 rounded-xl bg-orange-50 dark:bg-slate-800 text-[#E15B46]">
                  <Icon className="w-4 h-4" />
                </div>
              </div>

              <h3 className="font-bold text-slate-900 dark:text-white text-sm">
                {s.title}
              </h3>

              <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed font-normal">
                {s.desc}
              </p>

              {idx < steps.length - 1 && (
                <div className="hidden lg:block absolute -right-2 top-1/2 -translate-y-1/2 z-10 text-slate-300 dark:text-slate-700 pointer-events-none">
                  <ArrowRight className="w-4 h-4" />
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
};

