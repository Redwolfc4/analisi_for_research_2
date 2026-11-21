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

export const HeroSection: React.FC = () => {
  return (
    <section className="relative overflow-hidden min-h-[calc(100vh-5.5rem)] flex items-center pt-2 pb-12 sm:pb-16 lg:pb-20">
      {/* Ambient Hero Glow Effects */}
      <div className="absolute top-1/4 -left-20 w-80 h-80 bg-[#E15B46]/10 dark:bg-[#E15B46]/15 rounded-full blur-3xl pointer-events-none -z-10" />
      <div className="absolute top-1/3 -right-20 w-80 h-80 bg-amber-500/10 dark:bg-sky-500/10 rounded-full blur-3xl pointer-events-none -z-10" />

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-center w-full">
        {/* Left Column: Editorial Headline & Actions (7 Cols on LG) */}
        <div className="lg:col-span-7 space-y-6">
          <div className="flex flex-wrap items-center gap-2">
            <span className="px-3 py-1 rounded-full text-xs font-mono font-medium bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
              YOLOv8n E2 Stage 2
            </span>
            <span className="px-3 py-1 rounded-full text-xs font-mono font-medium bg-emerald-50 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
              mAP50 96.28%
            </span>
          </div>

          <div className="space-y-4">
            <h1 className="text-3xl sm:text-5xl lg:text-5xl font-extrabold tracking-tight text-slate-900 dark:text-white leading-[1.15]">
              Deteksi Sushi Berbasis AI dan Estimasi Kalori yang{" "}
              <span className="text-[#E15B46]">Transparan</span>
            </h1>

            <p className="text-base sm:text-lg text-slate-600 dark:text-slate-300 leading-relaxed font-normal max-w-2xl">
              Platform computer vision cerdas berbasis <strong className="text-slate-900 dark:text-white font-semibold">YOLOv8</strong> untuk mendeteksi jenis sushi, menghitung objek secara bertingkat, dan menyajikan estimasi kalori transparan secara real-time didukung basis data resmi (<span className="text-slate-900 dark:text-white font-medium">MEXT Japan</span> & <span className="text-slate-900 dark:text-white font-medium">USDA FDC</span>).
            </p>
          </div>

          {/* Action CTAs */}
          <div className="flex flex-wrap items-center gap-4 pt-2">
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl text-sm sm:text-base font-semibold bg-[#E15B46] hover:bg-[#C74431] text-white shadow-subtle active:scale-[0.98] transition-all"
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

          {/* Key Quick Research Indicators - Clean & Borderless */}
          <div className="pt-2 grid grid-cols-3 gap-3 text-xs">
            <div className="p-2.5 rounded-xl bg-slate-100/60 dark:bg-slate-900/40 border border-slate-200/60 dark:border-slate-800/60">
              <span className="text-slate-500 dark:text-slate-400 block text-[10px]">Kecepatan Inferensi:</span>
              <span className="font-mono font-bold text-slate-900 dark:text-white text-sm">6.94 ms</span>
              <span className="text-[10px] text-emerald-600 dark:text-emerald-400 block font-medium">CUDA GPU Warm</span>
            </div>
            <div className="p-2.5 rounded-xl bg-slate-100/60 dark:bg-slate-900/40 border border-slate-200/60 dark:border-slate-800/60">
              <span className="text-slate-500 dark:text-slate-400 block text-[10px]">Standar Nutrisi:</span>
              <span className="font-mono font-bold text-emerald-600 dark:text-emerald-400 text-xs">MEXT & USDA</span>
              <span className="text-[10px] text-slate-400 block">Basis Data Resmi</span>
            </div>
            <div className="p-2.5 rounded-xl bg-slate-100/60 dark:bg-slate-900/40 border border-slate-200/60 dark:border-slate-800/60">
              <span className="text-slate-500 dark:text-slate-400 block text-[10px]">Cakupan Hirarki:</span>
              <span className="font-mono font-bold text-slate-900 dark:text-white text-sm">11 Hidangan</span>
              <span className="text-[10px] text-slate-400 block">10 Topping Komponen</span>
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

            {/* Realistic Bounding Box Overlays (Exact Ground Truth Coordinates) */}
            {/* Box 1: Aburi Salmon Nigiri */}
            <div
              style={{ left: "48.8%", top: "65.9%", width: "7.6%", height: "20.5%" }}
              className="absolute border-2 border-orange-500 bg-orange-500/15 rounded-sm pointer-events-none"
            >
              <div className="absolute -top-5 left-0 px-1 py-0.2 text-[8px] font-mono font-bold rounded bg-slate-950/90 text-orange-300 border border-orange-500/60 whitespace-nowrap">
                aburi_salmon 94%
              </div>
            </div>

            {/* Box 2: Kani Nigiri */}
            <div
              style={{ left: "53.0%", top: "15.3%", width: "7.8%", height: "24.1%" }}
              className="absolute border-2 border-amber-400 bg-amber-400/15 rounded-sm pointer-events-none"
            >
              <div className="absolute -top-5 left-0 px-1 py-0.2 text-[8px] font-mono font-bold rounded bg-slate-950/90 text-amber-300 border border-amber-400/60 whitespace-nowrap">
                kani_nigiri 93%
              </div>
            </div>

            {/* Box 3: Corn Mayo Gunkan */}
            <div
              style={{ left: "20.4%", top: "62.3%", width: "11.4%", height: "18.3%" }}
              className="absolute border-2 border-yellow-400 bg-yellow-400/15 rounded-sm pointer-events-none"
            >
              <div className="absolute -top-5 left-0 px-1 py-0.2 text-[8px] font-mono font-bold rounded bg-slate-950/90 text-yellow-300 border border-yellow-400/60 whitespace-nowrap">
                corn_mayo 91%
              </div>
            </div>

            {/* Box 4: Tobiko Gunkan */}
            <div
              style={{ left: "24.7%", top: "15.7%", width: "11.2%", height: "12.2%" }}
              className="absolute border-2 border-rose-500 bg-rose-500/15 rounded-sm pointer-events-none"
            >
              <div className="absolute -top-5 left-0 px-1 py-0.2 text-[8px] font-mono font-bold rounded bg-slate-950/90 text-rose-300 border border-rose-500/60 whitespace-nowrap">
                tobiko_gunkan 83%
              </div>
            </div>

            {/* Box 5: Kappa Maki */}
            <div
              style={{ left: "75.9%", top: "46.7%", width: "7.5%", height: "10.1%" }}
              className="absolute border-2 border-emerald-400 bg-emerald-400/15 rounded-sm pointer-events-none"
            >
              <div className="absolute -top-5 left-0 px-1 py-0.2 text-[8px] font-mono font-bold rounded bg-slate-950/90 text-emerald-300 border border-emerald-400/60 whitespace-nowrap">
                kappa_maki 89%
              </div>
            </div>

            {/* Floating Live Inspection Card */}
            <div className="absolute bottom-3 left-3 right-3 p-3 rounded-2xl bg-white/95 dark:bg-[#0f172a]/95 backdrop-blur-md border border-slate-200/80 dark:border-slate-800 shadow-lg text-xs space-y-2">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-1.5 font-semibold text-slate-800 dark:text-slate-100">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500" />
                  <span>Demo Deteksi Piring Komersial #0344</span>
                </div>
                <span className="font-mono text-[10px] text-slate-400">
                  YOLOv8n Active
                </span>
              </div>

              <div className="grid grid-cols-2 gap-2 pt-1 border-t border-slate-100 dark:border-slate-800/80 font-mono text-[11px]">
                <div className="flex items-center gap-1 text-slate-600 dark:text-slate-300">
                  <Scale className="w-3 h-3 text-amber-500" />
                  <span>Ref: 194.0 g (7 pcs)</span>
                </div>
                <div className="flex items-center gap-1 text-[#E15B46] font-bold text-right justify-end">
                  <Flame className="w-3 h-3" />
                  <span>Est: 274.89 kcal (B2)</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

