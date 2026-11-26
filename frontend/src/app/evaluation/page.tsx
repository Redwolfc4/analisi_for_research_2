"use client";

import React, { useState } from "react";
import Link from "next/link";
import Image from "next/image";
import { SiteHeader } from "@/components/layout/SiteHeader";
import { SiteFooter } from "@/components/layout/SiteFooter";
import { PageContainer } from "@/components/layout/PageContainer";
import { SectionHeading } from "@/components/editorial/SectionHeading";
import { EVALUATION_METRICS } from "@/content/evaluation";
import {
  Award,
  TrendingUp,
  BarChart3,
  CheckCircle2,
  Zap,
  ArrowRight,
  Maximize2,
} from "lucide-react";

export default function EvaluationPage() {
  const [selectedPlotIndex, setSelectedPlotIndex] = useState<number>(0);

  const activePlot = EVALUATION_METRICS.evaluationPlots[selectedPlotIndex];

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#060913] text-slate-800 dark:text-slate-100 transition-colors font-sans antialiased">
      <SiteHeader />

      <PageContainer>
        {/* Header Breadcrumb & Title */}
        <div className="space-y-4">
          <div className="flex items-center gap-2 text-xs font-mono text-slate-500">
            <Link href="/" className="hover:text-[#E15B46]">Beranda</Link>
            <span>/</span>
            <span className="text-[#E15B46] font-semibold">Hasil Evaluasi & Benchmark</span>
          </div>

          <SectionHeading
            badge="Benchmark & Validation Results"
            title="Benchmark Performa AI & Evaluasi Akurasi Model"
            description="Pengujian kuantitatif performa model YOLOv8n E2 pada dataset sushi komersial yang merefleksikan kondisi pencahayaan dan penataan piring restoran nyata."
          />
        </div>

        {/* 4 Top KPI Cards */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span>Akurasi mAP@0.50</span>
              <Award className="w-4 h-4 text-emerald-500" />
            </div>
            <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
              {EVALUATION_METRICS.overall.map50}%
            </div>
            <p className="text-xs text-emerald-600 dark:text-emerald-400 font-medium">
              +7.88% dibanding Baseline E1
            </p>
          </div>

          <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span>Presisi Model (Precision)</span>
              <CheckCircle2 className="w-4 h-4 text-sky-500" />
            </div>
            <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
              {EVALUATION_METRICS.overall.precision}%
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Tingkat kesalahan false positive minimal
            </p>
          </div>

          <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span>Daya Ingat (Recall)</span>
              <TrendingUp className="w-4 h-4 text-purple-500" />
            </div>
            <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
              {EVALUATION_METRICS.overall.recall}%
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Mendeteksi 92.8% objek nyata pada piring
            </p>
          </div>

          <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
            <div className="flex items-center justify-between text-xs text-slate-500">
              <span>Latensi Inferensi GPU</span>
              <Zap className="w-4 h-4 text-amber-500" />
            </div>
            <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
              {EVALUATION_METRICS.overall.warm_gpu_latency_ms} <span className="text-sm font-normal text-slate-400">ms</span>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Real-time conveyor belt inspection ready
            </p>
          </div>
        </section>

        {/* Real Evaluation Plots Viewer */}
        <section className="space-y-6">
          <div className="flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-[#E15B46]" />
            <h3 className="text-xl font-bold text-slate-900 dark:text-white">
              Galeri Kurva & Plot Evaluasi Asli (Ultralytics Artifacts)
            </h3>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            {/* Left: Plot Thumbnail Selector (4 Cols on LG) */}
            <div className="lg:col-span-4 space-y-2.5">
              {EVALUATION_METRICS.evaluationPlots.map((plot, idx) => (
                <button
                  key={plot.title}
                  type="button"
                  onClick={() => setSelectedPlotIndex(idx)}
                  className={`w-full p-4 rounded-2xl text-left border transition-all ${
                    selectedPlotIndex === idx
                      ? "bg-white dark:bg-[#0f172a] border-[#E15B46] shadow-subtle"
                      : "bg-slate-100/70 dark:bg-slate-900/40 border-transparent hover:bg-white dark:hover:bg-[#0f172a]"
                  }`}
                >
                  <div className="font-bold text-sm text-slate-900 dark:text-white">
                    {plot.title}
                  </div>
                  <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 line-clamp-2">
                    {plot.caption}
                  </p>
                </button>
              ))}
            </div>

            {/* Right: Large Plot Display (8 Cols on LG) */}
            <div className="lg:col-span-8 p-4 rounded-3xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-4">
              <div className="flex items-center justify-between pb-2 border-b border-slate-100 dark:border-slate-800">
                <span className="font-bold text-slate-900 dark:text-white text-sm sm:text-base">
                  {activePlot.title}
                </span>
                <span className="flex items-center gap-1 text-[11px] font-mono text-slate-400">
                  <Maximize2 className="w-3 h-3" />
                  Resolusi Penuh
                </span>
              </div>

              <div className="relative aspect-[16/10] w-full rounded-2xl overflow-hidden bg-slate-100 dark:bg-slate-950 border border-slate-200/80 dark:border-slate-800">
                <Image
                  src={activePlot.src}
                  alt={activePlot.alt}
                  fill
                  sizes="(max-width: 1024px) 100vw, 65vw"
                  className="object-contain"
                />
              </div>

              <p className="text-xs text-slate-600 dark:text-slate-400 leading-relaxed font-mono">
                {activePlot.caption}
              </p>
            </div>
          </div>
        </section>

        {/* Comparative Benchmark E1 vs E2 Table */}
        <section className="space-y-4">
          <h3 className="text-lg font-bold text-slate-900 dark:text-white">
            Perbandingan Eksperimen & Evolusi Model (E1, E2, E7, E8)
          </h3>

          <div className="rounded-2xl border border-slate-200/90 dark:border-slate-800 bg-white dark:bg-[#0f172a] overflow-hidden shadow-subtle dark:shadow-none">
            <table className="w-full text-left text-xs font-mono">
              <thead className="bg-slate-50 dark:bg-slate-900/60 text-slate-500 border-b border-slate-200 dark:border-slate-800">
                <tr>
                  <th className="py-3 px-4 font-sans font-medium">Eksperimen</th>
                  <th className="py-3 px-4 font-medium">Epochs</th>
                  <th className="py-3 px-4 font-medium">mAP@50</th>
                  <th className="py-3 px-4 font-medium">Precision</th>
                  <th className="py-3 px-4 font-medium">Recall</th>
                  <th className="py-3 px-4 font-medium">F1-Score</th>
                  <th className="py-3 px-4 font-sans font-medium">Karakteristik Model</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-800 font-normal">
                {EVALUATION_METRICS.experimentComparison.map((exp) => (
                  <tr
                    key={exp.experiment}
                    className={exp.experiment.includes("Model Aktif") ? "bg-[#FFF1EE]/40 dark:bg-rose-950/20" : ""}
                  >
                    <td className="py-3 px-4 font-sans font-bold text-slate-900 dark:text-white">
                      {exp.experiment}
                    </td>
                    <td className="py-3 px-4 text-slate-600 dark:text-slate-400">{exp.epochs}</td>
                    <td className="py-3 px-4 font-bold text-[#E15B46]">{exp.map50}%</td>
                    <td className="py-3 px-4 text-slate-700 dark:text-slate-300">{exp.precision}%</td>
                    <td className="py-3 px-4 text-slate-700 dark:text-slate-300">{exp.recall}%</td>
                    <td className="py-3 px-4 text-slate-700 dark:text-slate-300">{exp.f1_score}%</td>
                    <td className="py-3 px-4 font-sans text-slate-500 text-[11px]">{exp.note}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* Per-Class Metric Performance */}
        <section className="space-y-4">
          <h3 className="text-lg font-bold text-slate-900 dark:text-white">
            Kinerja Deteksi Per Kelas (Unified 21-Class — Test Set)
          </h3>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {EVALUATION_METRICS.perClassPerformance.map((cls) => (
              <div
                key={cls.name}
                className="p-4 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-2 text-xs font-mono"
              >
                <div className="font-bold text-slate-900 dark:text-white font-sans truncate" title={cls.name}>
                  {cls.name}
                </div>
                <div className="grid grid-cols-3 gap-2 pt-1 border-t border-slate-100 dark:border-slate-800 text-[11px]">
                  <div>
                    <span className="text-slate-400 block font-sans">mAP50</span>
                    <span className="font-bold text-[#E15B46]">{cls.map50}%</span>
                  </div>
                  <div>
                    <span className="text-slate-400 block font-sans">Presisi</span>
                    <span className="text-slate-700 dark:text-slate-300">{cls.precision}%</span>
                  </div>
                  <div>
                    <span className="text-slate-400 block font-sans">Recall</span>
                    <span className="text-slate-700 dark:text-slate-300">{cls.recall}%</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Bottom CTA */}
        <div className="p-8 rounded-3xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none flex flex-col sm:flex-row items-center justify-between gap-6">
          <div className="space-y-1 text-center sm:text-left">
            <h4 className="text-lg font-bold text-slate-900 dark:text-white">
              Ingin Menjalankan Inferensi Pada Citra Anda?
            </h4>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Akses Sushi AI Visualizer Studio untuk menguji model dengan parameter kustom.
            </p>
          </div>

          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 px-6 py-3 rounded-xl text-sm font-semibold bg-[#E15B46] hover:bg-[#C74431] text-white shadow-subtle shrink-0"
          >
            <span>Buka Dashboard</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </PageContainer>

      <SiteFooter />
    </div>
  );
}

