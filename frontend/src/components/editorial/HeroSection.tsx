"use client";

import React from "react";
import Image from "next/image";
import Link from "next/link";
import {
  ArrowRight,
  BookOpen,
  Activity,
  CheckCircle2,
  Scale,
  Flame,
} from "lucide-react";
import {
  GOLDEN_PLATE_DETECTIONS,
  GOLDEN_PLATE_METADATA,
} from "@/data/goldenPlateSample";
import { getClassVisualConfig } from "@/constants/classes";

export const HeroSection: React.FC = () => {
  return (
    <section className="relative overflow-hidden flex items-center pt-4 sm:pt-6 lg:pt-8 pb-10 sm:pb-14 lg:pb-16">
      {/* Ambient Hero Glow Effects */}
      <div className="absolute top-1/4 -left-20 w-80 h-80 bg-[#E15B46]/10 dark:bg-[#E15B46]/15 rounded-full blur-3xl pointer-events-none -z-10" />
      <div className="absolute top-1/3 -right-20 w-80 h-80 bg-amber-500/10 dark:bg-sky-500/10 rounded-full blur-3xl pointer-events-none -z-10" />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center w-full">
        {/* Left Column: Editorial Headline & Actions (7 Cols on LG) */}
        <div className="lg:col-span-7 space-y-6">
          {/* Top Hero Pill - Modern Vision AI Badge */}
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-medium bg-[#FFF1EE] dark:bg-rose-950/40 text-[#E15B46] dark:text-[#FF7A66] border border-[#FDBA74]/30 dark:border-rose-900/40 shadow-sm">
            <span className="flex h-2 w-2 rounded-full bg-[#E15B46] animate-pulse" />
            <span className="font-semibold">Vision AI Studio</span>
            <span className="text-slate-300 dark:text-slate-600">•</span>
            <span className="font-mono text-slate-700 dark:text-slate-300">YOLOv8 Edge Engine</span>
            <span className="text-slate-300 dark:text-slate-600">•</span>
            <span className="font-mono font-semibold text-emerald-600 dark:text-emerald-400">91.94% Test mAP50</span>
          </div>

          <div className="space-y-4">
            <h1 className="text-3xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight text-slate-900 dark:text-white leading-[1.12]">
              Deteksi Sushi Berbasis AI & Estimasi Kalori yang{" "}
              <span className="text-[#E15B46] bg-gradient-to-r from-[#E15B46] to-amber-500 bg-clip-text text-transparent">
                Transparan
              </span>
            </h1>

            <p className="text-base sm:text-lg text-slate-600 dark:text-slate-300 leading-relaxed font-normal max-w-2xl">
              Platform Computer Vision cerdas berbasis <strong className="text-slate-900 dark:text-white font-semibold">YOLOv8</strong> untuk mengenali aneka varian sushi dalam satu foto, menguraikan bahan secara akurat, dan menyajikan estimasi gizi terverifikasi standar resmi (<span className="text-slate-900 dark:text-white font-medium">MEXT Japan</span> & <span className="text-slate-900 dark:text-white font-medium">USDA FDC</span>).
            </p>
          </div>

          {/* Action CTAs */}
          <div className="flex flex-wrap items-center gap-4 pt-1">
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl text-sm sm:text-base font-semibold bg-[#E15B46] hover:bg-[#C74431] text-white shadow-lg shadow-orange-500/20 active:scale-[0.98] transition-all"
            >
              <Activity className="w-4 h-4" />
              <span>Mulai Analisis</span>
              <ArrowRight className="w-4 h-4" />
            </Link>

            <Link
              href="/docs"
              className="inline-flex items-center gap-2 px-5 py-3.5 rounded-xl text-sm sm:text-base font-medium border border-slate-300 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 bg-white/60 dark:bg-transparent transition-colors"
            >
              <BookOpen className="w-4 h-4" />
              <span>Dokumentasi Sistem</span>
            </Link>
          </div>

          {/* Key Quick Indicators - Clean, Borderless & Modern */}
          <div className="pt-2 grid grid-cols-3 gap-3 text-xs">
            <div className="p-3 rounded-2xl bg-white/70 dark:bg-slate-900/60 shadow-subtle dark:shadow-none space-y-1">
              <span className="text-slate-500 dark:text-slate-400 block text-[10px] font-medium uppercase tracking-wider">Inferensi Kilat</span>
              <span className="font-mono font-bold text-slate-900 dark:text-white text-sm sm:text-base block">6.94 ms</span>
              <span className="text-[10px] text-emerald-600 dark:text-emerald-400 block font-medium">CUDA GPU Warm</span>
            </div>
            <div className="p-3 rounded-2xl bg-white/70 dark:bg-slate-900/60 shadow-subtle dark:shadow-none space-y-1">
              <span className="text-slate-500 dark:text-slate-400 block text-[10px] font-medium uppercase tracking-wider">Standar Nutrisi</span>
              <span className="font-mono font-bold text-emerald-600 dark:text-emerald-400 text-sm sm:text-base block">MEXT & USDA</span>
              <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Basis Data Resmi</span>
            </div>
            <div className="p-3 rounded-2xl bg-white/70 dark:bg-slate-900/60 shadow-subtle dark:shadow-none space-y-1">
              <span className="text-slate-500 dark:text-slate-400 block text-[10px] font-medium uppercase tracking-wider">Cakupan Menu</span>
              <span className="font-mono font-bold text-slate-900 dark:text-white text-sm sm:text-base block">11 Hidangan</span>
              <span className="text-[10px] text-slate-500 dark:text-slate-400 block">10 Topping Komponen</span>
            </div>
          </div>
        </div>

        {/* Right Column: Hero High-Res Real Sushi Photo with Realistic AI Overlay (5 Cols on LG) */}
        <div className="lg:col-span-5 relative">
          <div className="relative rounded-3xl overflow-hidden border border-slate-200 dark:border-slate-800 shadow-2xl bg-slate-900 aspect-square max-w-md mx-auto lg:max-w-none group">
            {/* Real Camera Sushi Plate Image */}
            <Image
              src="/images/hero/hero-sushi-plate.jpg"
              alt="Piring Sushi Asli dengan Deteksi YOLOv8n"
              fill
              priority
              sizes="(max-width: 1024px) 100vw, 40vw"
              className="object-contain"
            />

            {/* Subtle Gradient Vignette */}
            <div className="absolute inset-0 bg-gradient-to-t from-slate-950/70 via-transparent to-black/10 pointer-events-none" />

            {/* Realistic Bounding Box Overlays (Exact Ground Truth Coordinates from Sample Data) */}
            {GOLDEN_PLATE_DETECTIONS.slice(0, 5).map((det) => {
              const visual = getClassVisualConfig(det.class);
              return (
                <div
                  key={det.id}
                  style={{
                    left: `${det.bbox.left}%`,
                    top: `${det.bbox.top}%`,
                    width: `${det.bbox.width}%`,
                    height: `${det.bbox.height}%`,
                  }}
                  className={`absolute border-2 ${visual.tailwind.border} ${visual.tailwind.bg} rounded-sm pointer-events-none`}
                >
                  <div
                    className={`absolute -top-5 left-0 px-1 py-0.2 text-[8px] font-mono font-bold rounded bg-slate-950/90 ${visual.tailwind.text} border ${visual.tailwind.badgeBorder} whitespace-nowrap`}
                  >
                    {det.class.replace("_nigiri", "")} {Math.round(det.conf * 100)}%
                  </div>
                </div>
              );
            })}

            {/* Floating Live Inspection Card - Sleek Glass */}
            <div className="absolute bottom-3 left-3 right-3 p-3.5 rounded-2xl bg-slate-900/90 dark:bg-[#0f172a]/95 backdrop-blur-md border border-slate-700/60 shadow-xl text-xs space-y-2">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-1.5 font-semibold text-white">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                  <span>Demo Deteksi Piring Komersial {GOLDEN_PLATE_METADATA.plateId}</span>
                </div>
                <span className="font-mono text-[10px] text-emerald-400 bg-emerald-950/60 px-2 py-0.5 rounded-full border border-emerald-800/60">
                  YOLOv8 Active
                </span>
              </div>

              <div className="grid grid-cols-2 gap-2 pt-1 font-mono text-[11px]">
                <div className="flex items-center gap-1 text-slate-300">
                  <Scale className="w-3 h-3 text-amber-400" />
                  <span>Ref: {GOLDEN_PLATE_METADATA.referenceWeightG.toFixed(1)} g ({GOLDEN_PLATE_METADATA.totalPieces} pcs)</span>
                </div>
                <div className="flex items-center gap-1 text-[#FF7A66] font-bold text-right justify-end">
                  <Flame className="w-3 h-3" />
                  <span>Est: {GOLDEN_PLATE_METADATA.estimatedKcalB2.toFixed(2)} kcal</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

