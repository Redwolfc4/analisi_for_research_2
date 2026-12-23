"use client";

import React, { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { ArrowRight, Layers, Cpu } from "lucide-react";
import { SectionHeading } from "@/components/editorial/SectionHeading";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import {
  GOLDEN_PLATE_DETECTIONS,
  GOLDEN_PLATE_METADATA,
} from "@/data/goldenPlateSample";
import { EVALUATION_METRICS } from "@/content/evaluation";
import { getClassVisualConfig } from "@/constants/classes";
import { PreviewMode } from "@/types";

export type { PreviewMode };

export const InteractiveDetectionPreview: React.FC = () => {
  const [mode, setMode] = useState<PreviewMode>("detected");
  const [hoveredId, setHoveredId] = useState<number | null>(null);

  return (
    <section id="preview-deteksi" className="space-y-8 scroll-mt-24 pt-6">
      <SectionHeading
        badge="Example"
        title="Detections on a test plate"
        description="Output of the E12 detector on one plate from the test set, with the recipe energy of each piece."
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
            Detections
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
            Test images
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
            Original photo
          </button>
        </div>

        <div className="hidden sm:flex items-center gap-2 text-xs font-mono text-slate-500">
          <Cpu className="w-3.5 h-3.5 text-[#E15B46]" />
          <span>YOLOv8n E12</span>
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
                  alt="YOLOv8n detections on a sushi plate"
                  fill
                  sizes="(max-width: 1024px) 100vw, 55vw"
                  className="object-contain"
                />

                {GOLDEN_PLATE_DETECTIONS.map((det) => {
                  const isHovered = hoveredId === det.id;
                  const visual = getClassVisualConfig(det.class);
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
                        visual.tailwind.border
                      } ${visual.tailwind.bg} ${
                        isHovered
                          ? "ring-2 ring-white scale-[1.03] z-30"
                          : "hover:ring-1 hover:ring-white z-10"
                      }`}
                    >
                      <div
                        className={`absolute -top-5 left-0 px-1.5 py-0.2 text-[9px] font-mono font-bold rounded bg-slate-950/95 shadow-md flex items-center gap-1 whitespace-nowrap border ${
                          visual.tailwind.badgeBorder
                        } ${visual.tailwind.text}`}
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
                src="/evaluation/test_predictions.jpg"
                alt="YOLOv8n predictions on nine test images"
                fill
                sizes="(max-width: 1024px) 100vw, 55vw"
                className="object-contain bg-slate-950"
              />
            )}

            {mode === "raw" && (
              <Image
                src="/images/hero/hero-sushi-plate.jpg"
                alt="Original photo of a sushi plate"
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
                    ? `${GOLDEN_PLATE_METADATA.totalPieces} pieces detected`
                    : mode === "val_batch"
                    ? "Predictions on nine test images"
                    : "Original photo without boxes"}
                </span>
              </div>
              <span className="text-[10px] font-mono text-slate-400 hidden sm:inline">
                Test mAP50: {EVALUATION_METRICS.overall.map50}%
              </span>
            </div>
          </div>

          <div className="flex items-center justify-between text-xs text-slate-500 px-1 max-w-xl mx-auto">
            <span>Plate 0344, test set</span>
            <span className="font-mono">640 × 640 px</span>
          </div>
        </div>

        {/* Right: Technical Explanation, Ingredient Deconstruction & CTA (5 Cols on LG) */}
        <div className="lg:col-span-5 space-y-5">
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <Badge variant="outline" size="sm">
                YOLOv8n E12
              </Badge>
              <span className="text-[11px] font-mono text-emerald-600 dark:text-emerald-400 font-medium">
                Recipe energy
              </span>
            </div>
            <h3 className="text-xl sm:text-2xl font-bold text-slate-900 dark:text-white">
              Pieces, weight and energy
            </h3>
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
              Each detected piece is shown with its reference recipe. The weights are reference values, not measurements.
            </p>
          </div>

          {/* Quick Metrics Cards */}
          <div className="grid grid-cols-3 gap-2.5">
            <div className="p-3 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 text-center space-y-1">
              <div className="text-[10px] uppercase font-semibold text-slate-500">Pieces</div>
              <div className="text-lg font-bold font-mono text-slate-900 dark:text-white">
                {GOLDEN_PLATE_METADATA.totalPieces} pcs
              </div>
            </div>
            <div className="p-3 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 text-center space-y-1">
              <div className="text-[10px] uppercase font-semibold text-slate-500">Reference weight</div>
              <div className="text-lg font-bold font-mono text-slate-900 dark:text-white">
                {GOLDEN_PLATE_METADATA.referenceWeightG.toFixed(1)} g
              </div>
            </div>
            <div className="p-3 rounded-2xl bg-[#FFF1EE] dark:bg-rose-950/40 border border-[#FDBA74]/50 dark:border-rose-900/50 text-center space-y-1">
              <div className="text-[10px] uppercase font-semibold text-[#E15B46] dark:text-[#FF7A66]">Energy (B2)</div>
              <div className="text-lg font-bold font-mono text-[#E15B46] dark:text-[#FF7A66]">
                {GOLDEN_PLATE_METADATA.estimatedKcalB2.toFixed(2)} kcal
              </div>
            </div>
          </div>

          {/* Per-Dish Anatomical Breakdown with Hover Synchrony */}
          <div className="space-y-2 font-mono text-xs max-h-[300px] overflow-y-auto pr-1">
            {GOLDEN_PLATE_DETECTIONS.map((det) => {
              const isHovered = hoveredId === det.id;
              const visual = getClassVisualConfig(det.class);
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
                      <span className={`w-2 h-2 rounded-full ${visual.tailwind.bg} ${visual.tailwind.border} border`} />
                      #{det.id} {det.class}
                    </span>
                    <span className="text-emerald-600 dark:text-emerald-400 font-bold">
                      {(det.conf * 100).toFixed(0)}%
                    </span>
                  </div>
                  <div className="text-[11px] font-sans text-slate-600 dark:text-slate-400 mt-1 flex items-center justify-between">
                    <span>
                      {det.toppingName} ({det.toppingG}g) + rice ({det.shariG}g)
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
                <span>Try your own photo in the studio</span>
                <ArrowRight className="w-4 h-4" />
              </Button>
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
};
