"use client";

import React, { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { ArrowRight, Layers, Cpu } from "lucide-react";
import { SectionHeading } from "@/components/editorial/SectionHeading";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";

type PreviewMode = "detected" | "val_batch" | "raw";

interface DetectionItem {
  id: number;
  class: string;
  conf: number;
  bbox: {
    left: number;
    top: number;
    width: number;
    height: number;
  };
  weightG: number;
  kcal: number;
  shariG: number;
  toppingG: number;
  toppingName: string;
  noriG: number;
  fdcId: string;
  borderColor: string;
  bgColor: string;
  textColor: string;
  badgeBorder: string;
}

const GOLDEN_PLATE_DETECTIONS: DetectionItem[] = [
  {
    id: 1,
    class: "aburi_salmon_nigiri",
    conf: 0.94,
    bbox: { left: 48.8, top: 65.9, width: 7.6, height: 20.5 },
    weightG: 34.0,
    kcal: 55.12,
    shariG: 20.0,
    toppingG: 14.0,
    toppingName: "Atlantic Salmon Seared",
    noriG: 0.0,
    fdcId: "FDC:175167",
    borderColor: "border-orange-500",
    bgColor: "bg-orange-500/15",
    textColor: "text-orange-400",
    badgeBorder: "border-orange-500/70",
  },
  {
    id: 2,
    class: "kani_nigiri",
    conf: 0.93,
    bbox: { left: 53.0, top: 15.3, width: 7.8, height: 24.1 },
    weightG: 34.0,
    kcal: 41.32,
    shariG: 20.0,
    toppingG: 13.0,
    toppingName: "Surimi Imitation Crab",
    noriG: 1.0,
    fdcId: "FDC:174203",
    borderColor: "border-amber-400",
    bgColor: "bg-amber-400/15",
    textColor: "text-amber-300",
    badgeBorder: "border-amber-400/70",
  },
  {
    id: 3,
    class: "corn_mayo_gunkan",
    conf: 0.91,
    bbox: { left: 20.4, top: 62.3, width: 11.4, height: 18.3 },
    weightG: 36.0,
    kcal: 68.40,
    shariG: 19.0,
    toppingG: 15.0,
    toppingName: "Sweet Corn & Mayo",
    noriG: 2.0,
    fdcId: "FDC:169999",
    borderColor: "border-yellow-400",
    bgColor: "bg-yellow-400/15",
    textColor: "text-yellow-300",
    badgeBorder: "border-yellow-400/70",
  },
  {
    id: 4,
    class: "tobiko_gunkan",
    conf: 0.83,
    bbox: { left: 24.7, top: 15.7, width: 11.2, height: 12.2 },
    weightG: 36.0,
    kcal: 52.09,
    shariG: 19.0,
    toppingG: 15.0,
    toppingName: "Fish Roe (Tobiko)",
    noriG: 2.0,
    fdcId: "FDC:175132",
    borderColor: "border-rose-500",
    bgColor: "bg-rose-500/15",
    textColor: "text-rose-400",
    badgeBorder: "border-rose-500/70",
  },
  {
    id: 5,
    class: "kappa_maki",
    conf: 0.89,
    bbox: { left: 75.9, top: 46.7, width: 7.5, height: 10.1 },
    weightG: 18.0,
    kcal: 19.32,
    shariG: 12.0,
    toppingG: 5.0,
    toppingName: "Cucumber with Peel",
    noriG: 1.0,
    fdcId: "FDC:168409",
    borderColor: "border-emerald-400",
    bgColor: "bg-emerald-400/15",
    textColor: "text-emerald-300",
    badgeBorder: "border-emerald-400/70",
  },
  {
    id: 6,
    class: "kappa_maki",
    conf: 0.88,
    bbox: { left: 81.0, top: 52.1, width: 7.0, height: 11.0 },
    weightG: 18.0,
    kcal: 19.32,
    shariG: 12.0,
    toppingG: 5.0,
    toppingName: "Cucumber with Peel",
    noriG: 1.0,
    fdcId: "FDC:168409",
    borderColor: "border-emerald-400",
    bgColor: "bg-emerald-400/15",
    textColor: "text-emerald-300",
    badgeBorder: "border-emerald-400/70",
  },
  {
    id: 7,
    class: "kappa_maki",
    conf: 0.88,
    bbox: { left: 81.4, top: 41.1, width: 7.1, height: 11.3 },
    weightG: 18.0,
    kcal: 19.32,
    shariG: 12.0,
    toppingG: 5.0,
    toppingName: "Cucumber with Peel",
    noriG: 1.0,
    fdcId: "FDC:168409",
    borderColor: "border-emerald-400",
    bgColor: "bg-emerald-400/15",
    textColor: "text-emerald-300",
    badgeBorder: "border-emerald-400/70",
  },
];

export const InteractiveDetectionPreview: React.FC = () => {
  const [mode, setMode] = useState<PreviewMode>("detected");
  const [hoveredId, setHoveredId] = useState<number | null>(null);

  return (
    <section id="preview-deteksi" className="space-y-8 scroll-mt-24 pt-6">
      <SectionHeading
        badge="Live AI Detection Preview"
        title="Inspeksi Hasil Deteksi & Anotasi Bounding Box Nyata"
        description="Pratinjau visual inferensi model YOLOv8n E2 Stage 2 pada citra piring sushi restoran. Bounding box mendeteksi hidangan secara presisi dan mengekstrak komponen untuk estimasi kalori deterministik."
      />

      {/* Mode Selector Tabs */}
      <div className="flex flex-wrap items-center justify-between gap-3 p-2 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none">
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={() => setMode("detected")}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all ${
              mode === "detected"
                ? "bg-[#E15B46] text-white shadow-subtle"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800/60"
            }`}
          >
            Piring Nigiri Restoran (Deteksi Bounding Box)
          </button>
          <button
            type="button"
            onClick={() => setMode("val_batch")}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all ${
              mode === "val_batch"
                ? "bg-[#E15B46] text-white shadow-subtle"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800/60"
            }`}
          >
            Batch Validasi Uji (Val Batch YOLOv8n)
          </button>
          <button
            type="button"
            onClick={() => setMode("raw")}
            className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all ${
              mode === "raw"
                ? "bg-[#E15B46] text-white shadow-subtle"
                : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800/60"
            }`}
          >
            Citra Mentah Kamera (Original Image)
          </button>
        </div>

        <div className="hidden sm:flex items-center gap-2 text-xs font-mono text-slate-500">
          <Cpu className="w-3.5 h-3.5 text-[#E15B46]" />
          <span>YOLOv8n E2 Stage 2</span>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left: Visual Preview Canvas Frame (7 Cols on LG) */}
        <div className="lg:col-span-7 space-y-4">
          <div className="relative rounded-3xl overflow-hidden border border-slate-200 dark:border-slate-800 bg-slate-950 aspect-square shadow-xl max-w-xl mx-auto">
            {mode === "detected" && (
              <>
                <Image
                  src="/images/hero/hero-sushi-plate.jpg"
                  alt="Hasil Deteksi YOLOv8n Piring Nigiri"
                  fill
                  sizes="(max-width: 1024px) 100vw, 55vw"
                  className="object-contain"
                />

                {/* 7 Exact Bounding Boxes matching YOLOv8n E2 Ground Truth */}
                {GOLDEN_PLATE_DETECTIONS.map((det) => {
                  const isHovered = hoveredId === det.id;
                  return (
                    <div
                      key={det.id}
                      onMouseEnter={() => setHoveredId(det.id)}
                      onMouseLeave={() => setHoveredId(null)}
                      style={{
                        left: `${det.bbox.left}%`,
                        top: `${det.bbox.top}%`,
                        width: `${det.bbox.width}%`,
                        height: `${det.bbox.height}%`,
                      }}
                      className={`absolute border-2 rounded transition-all cursor-pointer ${
                        det.borderColor
                      } ${det.bgColor} ${
                        isHovered
                          ? "ring-2 ring-white scale-[1.03] z-30"
                          : "hover:ring-1 hover:ring-white z-10"
                      }`}
                    >
                      <div
                        className={`absolute -top-5 left-0 px-1.5 py-0.2 text-[9px] font-mono font-bold rounded bg-slate-950/95 shadow-md flex items-center gap-1 whitespace-nowrap border ${
                          det.badgeBorder
                        } ${det.textColor}`}
                      >
                        <span>{det.class}</span>
                        <span className="font-extrabold">{det.conf.toFixed(2)}</span>
                      </div>
                    </div>
                  );
                })}
              </>
            )}

            {mode === "val_batch" && (
              <Image
                src="/evaluation/val_batch0_pred.jpg"
                alt="Validasi Batch Ground Truth YOLOv8n"
                fill
                sizes="(max-width: 1024px) 100vw, 55vw"
                className="object-contain bg-slate-950"
              />
            )}

            {mode === "raw" && (
              <Image
                src="/images/hero/hero-sushi-plate.jpg"
                alt="Citra Mentah Kamera Piring Sushi"
                fill
                sizes="(max-width: 1024px) 100vw, 55vw"
                className="object-contain"
              />
            )}

            {/* Bottom Status Bar on Visual Frame */}
            <div className="absolute bottom-3 left-3 right-3 flex items-center justify-between p-3 rounded-2xl bg-slate-900/90 backdrop-blur-md border border-slate-700/60 text-white text-xs">
              <div className="flex items-center gap-2">
                <Layers className="w-4 h-4 text-[#E15B46]" />
                <span className="font-semibold text-slate-100">
                  {mode === "detected"
                    ? "7 Objek Terdeteksi (YOLOv8n E2 Stage 2)"
                    : mode === "val_batch"
                    ? "Ground Truth Multikelas Validasi Private11"
                    : "Citra Kamera Resolusi Penuh (Tanpa Bounding Box)"}
                </span>
              </div>
              <span className="text-[10px] font-mono text-slate-400 hidden sm:inline">
                mAP50: 96.28% • 6.94 ms
              </span>
            </div>
          </div>

          <div className="flex items-center justify-between text-xs text-slate-500 px-1 max-w-xl mx-auto">
            <span>Citra Golden Plate #0344 (Private11 Test Set)</span>
            <span className="font-mono">Resolusi Asli: 640×640 px</span>
          </div>
        </div>

        {/* Right: Technical Explanation, Ingredient Deconstruction & CTA (5 Cols on LG) */}
        <div className="lg:col-span-5 space-y-5">
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <Badge variant="outline" size="sm">
                AI Vision Engine
              </Badge>
              <span className="text-[11px] font-mono text-emerald-600 dark:text-emerald-400 font-medium">
                Standar Gizi USDA & MEXT
              </span>
            </div>
            <h3 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
              Dekonstruksi Porsi & Analisis Nutrisi
            </h3>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
              Setiap objek sushi di piring dianalisis hingga ke level bahan penyusun (nasi cuka shari, protein topping, dan nori) untuk kalkulasi kalori dan makronutrisi yang akurat.
            </p>
          </div>

          {/* Quick Metrics Cards */}
          <div className="grid grid-cols-3 gap-2.5">
            <div className="p-3 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 text-center space-y-1">
              <div className="text-[10px] uppercase font-semibold text-slate-500">Objek</div>
              <div className="text-lg font-bold font-mono text-slate-900 dark:text-white">7 Pcs</div>
            </div>
            <div className="p-3 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 text-center space-y-1">
              <div className="text-[10px] uppercase font-semibold text-slate-500">Total Berat</div>
              <div className="text-lg font-bold font-mono text-slate-900 dark:text-white">194.0 g</div>
            </div>
            <div className="p-3 rounded-2xl bg-[#FFF1EE] dark:bg-rose-950/40 border border-[#FDBA74]/50 dark:border-rose-900/50 text-center space-y-1">
              <div className="text-[10px] uppercase font-semibold text-[#E15B46] dark:text-[#FF7A66]">Formula B2</div>
              <div className="text-lg font-bold font-mono text-[#E15B46] dark:text-[#FF7A66]">274.89 kcal</div>
            </div>
          </div>

          {/* Per-Dish Anatomical Breakdown with Hover Synchrony */}
          <div className="space-y-2 font-mono text-xs max-h-[300px] overflow-y-auto pr-1">
            {GOLDEN_PLATE_DETECTIONS.map((det) => {
              const isHovered = hoveredId === det.id;
              return (
                <div
                  key={det.id}
                  onMouseEnter={() => setHoveredId(det.id)}
                  onMouseLeave={() => setHoveredId(null)}
                  className={`p-2.5 rounded-xl border transition-all cursor-pointer ${
                    isHovered
                      ? "bg-slate-100 dark:bg-slate-800/80 border-[#E15B46]/60 shadow-sm"
                      : "bg-white dark:bg-[#0f172a] border-slate-200/90 dark:border-slate-800/80"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-sans font-semibold text-slate-900 dark:text-white flex items-center gap-1.5">
                      <span className={`w-2 h-2 rounded-full ${det.bgColor} ${det.borderColor} border`} />
                      #{det.id} {det.class}
                    </span>
                    <span className="text-emerald-600 dark:text-emerald-400 font-bold">
                      {(det.conf * 100).toFixed(0)}% Conf
                    </span>
                  </div>
                  <div className="text-[11px] font-sans text-slate-600 dark:text-slate-400 mt-1 flex items-center justify-between">
                    <span>
                      {det.toppingName} ({det.toppingG}g) + Shari ({det.shariG}g)
                    </span>
                    <span className="font-mono font-semibold text-slate-800 dark:text-slate-200">
                      {det.weightG}g • {det.kcal.toFixed(1)} kcal
                    </span>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Primary Action Button to Studio */}
          <div className="pt-2">
            <Link href="/dashboard" className="w-full block">
              <Button
                variant="primary"
                size="md"
                className="w-full justify-center gap-2 shadow-subtle text-xs sm:text-sm font-semibold"
              >
                <span>Buka Visualizer Studio untuk Coba Foto Anda</span>
                <ArrowRight className="w-4 h-4" />
              </Button>
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
};
