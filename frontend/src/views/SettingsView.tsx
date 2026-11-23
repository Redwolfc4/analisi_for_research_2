"use client";

import React, { useState } from "react";
import { Sliders, RotateCcw, Info, Check, CheckCircle2, Sparkles, RefreshCw } from "lucide-react";
import type { BaselineMethod, SettingsViewProps } from "@/types";
import { PARAMETER_BOUNDS, DEFAULT_ANALYSIS_PARAMETERS } from "@/constants/parameters";
import { ViewHeader } from "@/components/layout/ViewHeader";
import { Button } from "@/components/ui/Button";

export type { SettingsViewProps };

export const SettingsView: React.FC<SettingsViewProps> = ({
  parameters,
  onChange,
  disabled = false,
}) => {
  const [showResetBanner, setShowResetBanner] = useState(false);

  const isDefault =
    parameters.baselineMethod === DEFAULT_ANALYSIS_PARAMETERS.baselineMethod &&
    Math.abs(parameters.confThresh - DEFAULT_ANALYSIS_PARAMETERS.confThresh) < 0.001 &&
    Math.abs(parameters.iouThresh - DEFAULT_ANALYSIS_PARAMETERS.iouThresh) < 0.001 &&
    Math.abs(parameters.containmentThresh - DEFAULT_ANALYSIS_PARAMETERS.containmentThresh) < 0.001;

  const handleResetToDefault = () => {
    onChange(DEFAULT_ANALYSIS_PARAMETERS);
    setShowResetBanner(true);
    setTimeout(() => {
      setShowResetBanner(false);
    }, 4000);
  };

  const baselineOptions: {
    id: BaselineMethod;
    label: string;
    tag: string;
    description: string;
  }[] = [
      {
        id: "B0",
        label: "Baseline B0",
        tag: "Survei Hidangan Utuh",
        description: "Estimasi kalori langsung per potong sushi berdasarkan rujukan standar USDA FNDDS.",
      },
      {
        id: "B1",
        label: "Baseline B1",
        tag: "Densitas Energi Komposit",
        description: "Perkalian bobot porsi acuan dengan densitas kalori gabungan (kcal / 100g).",
      },
      {
        id: "B2",
        label: "Baseline B2 (Rekomendasi Pabrik)",
        tag: "Dekonstruksi Komponen",
        description: "Penjumlahan deterministik dari seluruh elemen resep: Shari + Topping + Nori + Saus.",
      },
    ];

  return (
    <div className="w-full space-y-6 sm:space-y-8 animate-fadeIn">
      {/* View Header with Reset to Default Action */}
      <ViewHeader
        title="Pengaturan Parameter"
        subtitle="Atur ambang batas sensitivitas model AI, filter duplikasi NMS, dan metode perhitungan kalori."
        icon={Sliders}
        badge={isDefault ? "Default Aktif" : "Modifikasi Kustom"}
        actions={
          <div className="flex items-center gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={handleResetToDefault}
              disabled={disabled || isDefault}
              className="text-slate-600 dark:text-slate-300 border-slate-300 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 disabled:opacity-50"
            >
              <RotateCcw className="w-3.5 h-3.5 mr-1.5" />
              Reset ke Default
            </Button>
          </div>
        }
      />

      {/* Success Notification Banner on Reset */}
      {showResetBanner && (
        <div className="p-4 bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-300 dark:border-emerald-800 rounded-2xl flex items-center justify-between text-xs text-emerald-800 dark:text-emerald-300 shadow-sm animate-fadeIn">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-emerald-100 dark:bg-emerald-900/60 rounded-xl text-emerald-600 dark:text-emerald-300">
              <CheckCircle2 className="w-5 h-5" />
            </div>
            <div>
              <span className="font-bold block text-sm">Pengaturan Berhasil Direset ke Standar Default!</span>
              <span className="text-[11px] opacity-90">
                Nilai telah dipulihkan ke: Metode B2, Confidence {(DEFAULT_ANALYSIS_PARAMETERS.confThresh * 100).toFixed(0)}%, IoU NMS {(DEFAULT_ANALYSIS_PARAMETERS.iouThresh * 100).toFixed(0)}%, dan Gunkan Containment {(DEFAULT_ANALYSIS_PARAMETERS.containmentThresh * 100).toFixed(0)}%.
              </span>
            </div>
          </div>
          <button
            onClick={() => setShowResetBanner(false)}
            className="text-emerald-700 dark:text-emerald-400 hover:text-emerald-900 font-semibold text-xs ml-4 px-2 py-1 rounded hover:bg-emerald-100 dark:hover:bg-emerald-900/40"
          >
            Tutup
          </button>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start w-full">
        {/* Left Column: Sliders & Selectors (7 Cols) */}
        <div className="lg:col-span-7 space-y-6">
          {/* Card 1: Baseline Calorie Method */}
          <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider">
                  Metode Perhitungan Kalori
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                  Pilih formula dekonstruksi gizi yang diterapkan pada hasil deteksi objek.
                </p>
              </div>
              <span className="text-[10px] font-mono font-medium px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-500">
                Default: B2
              </span>
            </div>

            <div className="grid grid-cols-1 gap-3">
              {baselineOptions.map((opt) => {
                const isActive = parameters.baselineMethod === opt.id;
                return (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() => onChange({ baselineMethod: opt.id })}
                    disabled={disabled}
                    className={`w-full p-4 rounded-xl text-left border transition-all flex items-start justify-between gap-3 ${isActive
                      ? "bg-[#FFF1EE] dark:bg-rose-950/40 border-[#E15B46] dark:border-rose-800 shadow-sm"
                      : "bg-slate-50 dark:bg-slate-900/50 border-slate-200 dark:border-slate-800 hover:border-slate-300 dark:hover:border-slate-700"
                      }`}
                  >
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className={`text-sm font-bold ${isActive ? "text-[#E15B46] dark:text-[#FF7A66]" : "text-slate-800 dark:text-slate-200"}`}>
                          {opt.label}
                        </span>
                        <span className="px-2 py-0.5 rounded text-[10px] font-mono font-medium bg-slate-200 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
                          {opt.tag}
                        </span>
                      </div>
                      <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                        {opt.description}
                      </p>
                    </div>

                    <div className={`w-5 h-5 rounded-full flex items-center justify-center shrink-0 mt-0.5 border ${isActive
                      ? "bg-[#E15B46] border-[#E15B46] text-white"
                      : "border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800"
                      }`}>
                      {isActive && <Check className="w-3 h-3 stroke-[3]" />}
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Card 2: AI Detection Thresholds */}
          <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div>
              <h3 className="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider">
                Ambang Batas Inferensi (Thresholds)
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Nilai ini memengaruhi kepekaan model YOLOv8n dan eliminasi objek duplikat.
              </p>
            </div>

            {/* Slider 1: Confidence */}
            <div className="space-y-2">
              <div className="flex justify-between items-center text-xs">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-slate-700 dark:text-slate-300">
                    Confidence Threshold
                  </span>
                  <span className="text-[10px] text-slate-400 font-mono">
                    (Default: {(DEFAULT_ANALYSIS_PARAMETERS.confThresh * 100).toFixed(0)}%)
                  </span>
                </div>
                <span className="font-mono font-bold text-[#E15B46] dark:text-[#FF7A66] px-2 py-0.5 rounded bg-orange-50 dark:bg-rose-950/50 border border-orange-200 dark:border-rose-900/40">
                  {(parameters.confThresh * 100).toFixed(0)}% ({parameters.confThresh.toFixed(2)})
                </span>
              </div>
              <input
                type="range"
                min={PARAMETER_BOUNDS.confThresh.min}
                max={PARAMETER_BOUNDS.confThresh.max}
                step={PARAMETER_BOUNDS.confThresh.step}
                value={parameters.confThresh}
                onChange={(e) => onChange({ confThresh: parseFloat(e.target.value) })}
                disabled={disabled}
                className="w-full h-2 bg-slate-200 dark:bg-slate-800 rounded-lg appearance-none cursor-pointer accent-[#E15B46]"
              />
              <div className="flex justify-between text-[10px] text-slate-400 font-mono">
                <span>0.05 (Sangat Peka)</span>
                <span>Standar Default: {DEFAULT_ANALYSIS_PARAMETERS.confThresh.toFixed(2)}</span>
                <span>0.95 (Sangat Ketat)</span>
              </div>
            </div>

            {/* Slider 2: IoU NMS */}
            <div className="space-y-2">
              <div className="flex justify-between items-center text-xs">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-slate-700 dark:text-slate-300">
                    IoU NMS Threshold (Anti-Duplikasi Box)
                  </span>
                  <span className="text-[10px] text-slate-400 font-mono">
                    (Default: {(DEFAULT_ANALYSIS_PARAMETERS.iouThresh * 100).toFixed(0)}%)
                  </span>
                </div>
                <span className="font-mono font-bold text-sky-600 dark:text-sky-400 px-2 py-0.5 rounded bg-sky-50 dark:bg-sky-950/50 border border-sky-200 dark:border-sky-900/40">
                  {(parameters.iouThresh * 100).toFixed(0)}% ({parameters.iouThresh.toFixed(2)})
                </span>
              </div>
              <input
                type="range"
                min={PARAMETER_BOUNDS.iouThresh.min}
                max={PARAMETER_BOUNDS.iouThresh.max}
                step={PARAMETER_BOUNDS.iouThresh.step}
                value={parameters.iouThresh}
                onChange={(e) => onChange({ iouThresh: parseFloat(e.target.value) })}
                disabled={disabled}
                className="w-full h-2 bg-slate-200 dark:bg-slate-800 rounded-lg appearance-none cursor-pointer accent-sky-500"
              />
              <div className="flex justify-between text-[10px] text-slate-400 font-mono">
                <span>0.10 (Agresif Buang Duplikat)</span>
                <span>Standar Default: {DEFAULT_ANALYSIS_PARAMETERS.iouThresh.toFixed(2)}</span>
                <span>0.90 (Toleransi Overlap Tinggi)</span>
              </div>
            </div>

            {/* Slider 3: Gunkan Containment */}
            <div className="space-y-2">
              <div className="flex justify-between items-center text-xs">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-slate-700 dark:text-slate-300">
                    Gunkan Containment Threshold (Penyerap Nori)
                  </span>
                  <span className="text-[10px] text-slate-400 font-mono">
                    (Default: {(DEFAULT_ANALYSIS_PARAMETERS.containmentThresh * 100).toFixed(0)}%)
                  </span>
                </div>
                <span className="font-mono font-bold text-emerald-600 dark:text-emerald-400 px-2 py-0.5 rounded bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200 dark:border-emerald-900/40">
                  {(parameters.containmentThresh * 100).toFixed(0)}% ({parameters.containmentThresh.toFixed(2)})
                </span>
              </div>
              <input
                type="range"
                min={PARAMETER_BOUNDS.containmentThresh.min}
                max={PARAMETER_BOUNDS.containmentThresh.max}
                step={PARAMETER_BOUNDS.containmentThresh.step}
                value={parameters.containmentThresh}
                onChange={(e) => onChange({ containmentThresh: parseFloat(e.target.value) })}
                disabled={disabled}
                className="w-full h-2 bg-slate-200 dark:bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-500"
              />
              <div className="flex justify-between text-[10px] text-slate-400 font-mono">
                <span>0.10 (Mudah Diserap)</span>
                <span>Standar Default: {DEFAULT_ANALYSIS_PARAMETERS.containmentThresh.toFixed(2)}</span>
                <span>0.90 (Ketat Irisan Penuh)</span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column: Default Presets & Practical Guide (5 Cols) */}
        <div className="lg:col-span-5 space-y-6">
          {/* Card: Konfigurasi Standar Default */}
          <div className="p-6 rounded-2xl bg-gradient-to-br from-white via-[#FFF9F6] to-white dark:from-[#0f172a] dark:via-[#131b2e] dark:to-[#0f172a] border border-[#FDBA74]/40 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-slate-900 dark:text-white font-bold text-sm">
                <Sparkles className="w-4 h-4 text-[#E15B46]" />
                <span>Konfigurasi Standar Pabrik</span>
              </div>
              <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-semibold ${isDefault
                ? "bg-emerald-100 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-400 border border-emerald-300 dark:border-emerald-800"
                : "bg-amber-100 dark:bg-amber-950/60 text-amber-700 dark:text-amber-400 border border-amber-300 dark:border-amber-800"
                }`}>
                {isDefault ? "Aktif Sesuai Default" : "Telah Dimodifikasi"}
              </span>
            </div>

            <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              Nilai standar yang diuji dan dioptimalkan untuk deteksi piring sushi menggunakan arsitektur YOLOv8n E2:
            </p>

            <div className="space-y-2 text-xs font-mono">
              <div className="flex justify-between p-2 rounded-lg bg-slate-50 dark:bg-slate-900/60 border border-slate-200/60 dark:border-slate-800">
                <span className="text-slate-600 dark:text-slate-400">Metode Baseline:</span>
                <span className="font-bold text-slate-900 dark:text-white">B2 (Dekonstruksi Resep)</span>
              </div>
              <div className="flex justify-between p-2 rounded-lg bg-slate-50 dark:bg-slate-900/60 border border-slate-200/60 dark:border-slate-800">
                <span className="text-slate-600 dark:text-slate-400">Confidence Threshold:</span>
                <span className="font-bold text-[#E15B46]">
                  {DEFAULT_ANALYSIS_PARAMETERS.confThresh.toFixed(2)} ({(DEFAULT_ANALYSIS_PARAMETERS.confThresh * 100).toFixed(0)}%)
                </span>
              </div>
              <div className="flex justify-between p-2 rounded-lg bg-slate-50 dark:bg-slate-900/60 border border-slate-200/60 dark:border-slate-800">
                <span className="text-slate-600 dark:text-slate-400">IoU NMS Threshold:</span>
                <span className="font-bold text-sky-600 dark:text-sky-400">
                  {DEFAULT_ANALYSIS_PARAMETERS.iouThresh.toFixed(2)} ({(DEFAULT_ANALYSIS_PARAMETERS.iouThresh * 100).toFixed(0)}%)
                </span>
              </div>
              <div className="flex justify-between p-2 rounded-lg bg-slate-50 dark:bg-slate-900/60 border border-slate-200/60 dark:border-slate-800">
                <span className="text-slate-600 dark:text-slate-400">Gunkan Containment:</span>
                <span className="font-bold text-emerald-600 dark:text-emerald-400">
                  {DEFAULT_ANALYSIS_PARAMETERS.containmentThresh.toFixed(2)} ({(DEFAULT_ANALYSIS_PARAMETERS.containmentThresh * 100).toFixed(0)}%)
                </span>
              </div>
            </div>

            {!isDefault && (
              <Button
                type="button"
                variant="primary"
                size="sm"
                onClick={handleResetToDefault}
                className="w-full gap-2 text-xs shadow-subtle mt-2"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                Pulihkan Semua ke Standar Default
              </Button>
            )}
          </div>

          {/* Card: Panduan Parameter Praktis */}
          <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-4">
            <div className="flex items-center gap-2 text-slate-900 dark:text-white font-bold text-sm">
              <Info className="w-4 h-4 text-[#E15B46]" />
              <span>Panduan Parameter Praktis</span>
            </div>

            <div className="space-y-3 text-xs text-slate-600 dark:text-slate-400 leading-relaxed">
              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-1">
                <strong className="text-slate-900 dark:text-slate-200 block">Kapan menaikkan Confidence?</strong>
                <p>Jika model mendeteksi objek non-makanan atau salah menebak piring sebagai sushi, naikkan ke 0.40–0.50.</p>
              </div>

              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-1">
                <strong className="text-slate-900 dark:text-slate-200 block">Kapan menurunkan IoU NMS?</strong>
                <p>Jika satu potong sushi terdeteksi dengan dua kotak dobel yang bertumpuk, turunkan threshold NMS agar kotak duplikat dibuang.</p>
              </div>

              <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-1">
                <strong className="text-slate-900 dark:text-slate-200 block">Apa fungsi Gunkan Containment?</strong>
                <p>Mencegah kalori rumput laut nori terhitung dua kali lipat pada hidangan gunkan yang terdeteksi bersama norinya.</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
