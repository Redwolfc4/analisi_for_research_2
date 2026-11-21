"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { SiteHeader } from "@/components/layout/SiteHeader";
import { SiteFooter } from "@/components/layout/SiteFooter";
import { PageContainer } from "@/components/layout/PageContainer";
import { HeroSection } from "@/components/editorial/HeroSection";
import { HowItWorksSection } from "@/components/editorial/HowItWorksSection";
import { InteractiveDetectionPreview } from "@/components/editorial/InteractiveDetectionPreview";
import { DatasetGallery } from "@/components/editorial/DatasetGallery";
import { AiTechnologySection } from "@/components/editorial/AiTechnologySection";
import { SectionHeading } from "@/components/editorial/SectionHeading";
import { FAQAccordion } from "@/components/editorial/FAQAccordion";
import { apiClient } from "@/lib/api-client";
import { HealthResponse } from "@/types/api";
import { EVALUATION_METRICS } from "@/content/evaluation";
import {
  ArrowRight,
  BookOpen,
  Award,
  Zap,
  TrendingUp,
  CheckCircle2,
  ExternalLink,
} from "lucide-react";

export default function HomePage() {
  const [backendHealth, setBackendHealth] = useState<HealthResponse | null>(null);
  const [isHealthChecking, setIsHealthChecking] = useState(false);

  useEffect(() => {
    let isMounted = true;
    const initBackend = async () => {
      setIsHealthChecking(true);
      try {
        const health = await apiClient.checkHealth();
        if (isMounted) setBackendHealth(health);
      } catch {
        if (isMounted) setBackendHealth(null);
      } finally {
        if (isMounted) setIsHealthChecking(false);
      }
    };

    initBackend();
    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#060913] text-slate-800 dark:text-slate-100 transition-colors font-sans antialiased">
      {/* Shared Site Header */}
      <SiteHeader
        backendHealth={backendHealth}
        isHealthChecking={isHealthChecking}
      />

      <PageContainer>
        {/* SECTION 1: HERO */}
        <HeroSection />

        {/* SECTION 2: WHY SUSHI AI / VALUE PROPOSITION */}
        <section id="why-sushi-ai" className="space-y-8 scroll-mt-28 pt-8">
          <SectionHeading
            badge="Mengapa Sushi AI"
            title="Solusi Cerdas Pelacakan Nutrisi & Analisis Porsi Kuliner"
            description="Mengeliminasi tebakan manual yang lambat dan rentan salah. Sushi AI menghadirkan otomatisasi pengenalan hidangan dan rincian gizi instan untuk kebutuhan konsumen, restoran, dan pengembang aplikasi kebugaran."
          />

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-3">
              <div className="w-8 h-8 rounded-xl bg-orange-50 dark:bg-slate-800 text-[#E15B46] flex items-center justify-center font-bold text-xs font-mono">
                01
              </div>
              <h3 className="font-bold text-slate-900 dark:text-white text-base">
                Tantangan Akurasi Kalori
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Sushi memiliki densitas kalori yang sangat dinamis: sepotong aburi salmon nigiri dengan mayones memiliki energi 82 kcal, sedangkan kappa maki hanya 19 kcal. Estimasi global per porsi tanpa pengenalan jenis objek memicu deviasi hingga lebih dari 50%.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-3">
              <div className="w-8 h-8 rounded-xl bg-emerald-50 dark:bg-slate-800 text-emerald-600 dark:text-emerald-400 flex items-center justify-center font-bold text-xs font-mono">
                02
              </div>
              <h3 className="font-bold text-slate-900 dark:text-white text-base">
                Deteksi Multi-Objek Instan
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Didukung model neural YOLOv8n untuk mengenali piring berisi aneka jenis sushi sekaligus hanya dalam satu kali foto, membedakan hidangan utuh dan komponen pembungkus secara presisi.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-3">
              <div className="w-8 h-8 rounded-xl bg-purple-50 dark:bg-slate-800 text-purple-600 dark:text-purple-400 flex items-center justify-center font-bold text-xs font-mono">
                03
              </div>
              <h3 className="font-bold text-slate-900 dark:text-white text-base">
                Transparansi Nutrisi & Bahan
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Menyajikan rincian gramasi bahan baku (nasi shari, protein ikan/seafood, nori, dan saus) yang dipetakan secara deterministik ke basis data komposisi gizi resmi USDA dan MEXT Japan.
              </p>
            </div>
          </div>
        </section>

        {/* SECTION 3: HOW IT WORKS */}
        <HowItWorksSection />

        {/* SECTION 4: AI TECHNOLOGY & ARCHITECTURE */}
        <AiTechnologySection />

        {/* SECTION 5: DATASET EXPLORATION */}
        <DatasetGallery />

        {/* SECTION 6: LIVE AI DETECTION PREVIEW (IMAGE SHOWCASE) */}
        <InteractiveDetectionPreview />

        {/* SECTION 7: DATA ACCURACY & NUTRITION STANDARDS */}
        <section id="nutrition-standards" className="space-y-8 scroll-mt-24 pt-6">
          <SectionHeading
            badge="Standar Akurasi & Data Gizi"
            title="Akurasi Tinggi Berbasis Standar Gizi Resmi Terverifikasi"
            description="Sushi AI mengintegrasikan model Computer Vision canggih dengan basis data gizi resmi internasional untuk menyajikan informasi kalori dan makronutrisi yang transparan dan dapat diandalkan."
          />

          <div className="p-6 sm:p-8 rounded-3xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-2.5 text-slate-900 dark:text-white font-bold text-base sm:text-lg">
              <div className="w-8 h-8 rounded-xl bg-emerald-50 dark:bg-emerald-950/50 text-emerald-600 dark:text-emerald-400 flex items-center justify-center">
                <CheckCircle2 className="w-5 h-5" />
              </div>
              <span>Basis Data Nutrisi Terakreditasi Global</span>
            </div>

            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
              Setiap deteksi sushi dipetakan secara otomatis ke profil bahan baku terverifikasi dari <strong className="text-slate-900 dark:text-white font-semibold">USDA FoodData Central</strong> dan <strong className="text-slate-900 dark:text-white font-semibold">MEXT Japan Standard Tables</strong>. Sistem menghitung gramasi porsi kanonis, karbohidrat, protein, lemak, dan kalori secara konsisten untuk setiap jenis hidangan sushi komersial.
            </p>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-2">
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-1">
                <div className="text-[10px] uppercase font-bold text-slate-500">Pengenalan Hidangan</div>
                <div className="text-xs sm:text-sm font-semibold text-emerald-600 dark:text-emerald-400">
                  Model AI YOLOv8n (96.28% Akurasi)
                </div>
                <p className="text-[11px] text-slate-500">Klasifikasi otomatis 11 menu sushi</p>
              </div>
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-1">
                <div className="text-[10px] uppercase font-bold text-slate-500">Dekonstruksi Porsi</div>
                <div className="text-xs sm:text-sm font-semibold text-amber-600 dark:text-amber-400">
                  Komponen Bahan Terukur
                </div>
                <p className="text-[11px] text-slate-500">Isolasi shari, topping, nori & saus</p>
              </div>
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-1">
                <div className="text-[10px] uppercase font-bold text-slate-500">Kalkulasi Kalori</div>
                <div className="text-xs sm:text-sm font-semibold text-sky-600 dark:text-sky-400">
                  Standar Resmi USDA & MEXT
                </div>
                <p className="text-[11px] text-slate-500">Rujukan nutrisi baku terverifikasi</p>
              </div>
            </div>
          </div>
        </section>

        {/* SECTION 8: AI PERFORMANCE & BENCHMARK */}
        <section id="ai-performance" className="space-y-8 scroll-mt-24 pt-6">
          <SectionHeading
            badge="Performa & Keandalan AI"
            title="Performa Inferensi Skala Produksi yang Teruji"
            description="Didukung arsitektur YOLOv8n yang dioptimalkan untuk kecepatan pemrosesan real-time dan akurasi tinggi pada berbagai variasi pencahayaan restoran."
          />

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Tingkat Akurasi (mAP@0.50)</span>
                <Award className="w-4 h-4 text-emerald-500" />
              </div>
              <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
                {EVALUATION_METRICS.overall.map50}%
              </div>
              <p className="text-xs text-emerald-600 dark:text-emerald-400 font-medium">
                Akurasi tinggi pada 11 menu populer
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Presisi Deteksi (Precision)</span>
                <CheckCircle2 className="w-4 h-4 text-sky-500" />
              </div>
              <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
                {EVALUATION_METRICS.overall.precision}%
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Tingkat false positive sangat rendah
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Tingkat Temuan (Recall)</span>
                <TrendingUp className="w-4 h-4 text-purple-500" />
              </div>
              <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
                {EVALUATION_METRICS.overall.recall}%
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Mengenali objek di piring majemuk
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Kecepatan Pemrosesan</span>
                <Zap className="w-4 h-4 text-amber-500" />
              </div>
              <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
                {EVALUATION_METRICS.overall.warm_gpu_latency_ms} <span className="text-sm font-normal text-slate-400">ms</span>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Inferensi instan waktu-nyata
              </p>
            </div>
          </div>
        </section>

        {/* SECTION 9: REFERENCES & DATA PROVENANCE */}
        <section id="references" className="space-y-8 scroll-mt-24 pt-6">
          <SectionHeading
            badge="Basis Data Terpercaya"
            title="Didukung Rujukan Resmi Komposisi Pangan Global"
            description="Standar nutrisi baku yang menjadi acuan resmi kalkulasi energi dan makronutrisi pada platform Sushi AI."
          />

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3 shadow-subtle dark:shadow-none">
              <div className="flex items-center justify-between">
                <span className="font-bold text-slate-900 dark:text-white text-base">
                  USDA FoodData Central
                </span>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-blue-50 dark:bg-blue-950/50 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-800">
                  U.S. Dept of Agriculture
                </span>
              </div>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Profil gizi analitis bahan mentah terstandarisasi (Salmon FDC 175167, Surimi FDC 174203, Beras cuka FDC 168930, dan Mayones FDC 171009).
              </p>
              <div className="pt-2">
                <a
                  href="https://fdc.nal.usda.gov/"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#E15B46] hover:underline"
                >
                  <span>Buka Portal Resmi USDA FDC</span>
                  <ExternalLink className="w-3.5 h-3.5" />
                </a>
              </div>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3 shadow-subtle dark:shadow-none">
              <div className="flex items-center justify-between">
                <span className="font-bold text-slate-900 dark:text-white text-base">
                  MEXT Japan Standard Tables
                </span>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-50 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
                  8th Revised Edition (2020)
                </span>
              </div>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Standard Tables of Food Composition in Japan untuk rujukan bahan baku spesifik kuliner Jepang (Yaki Nori panggang MEXT 09004 dan Belut Unagi MEXT 10234).
              </p>
              <div className="pt-2">
                <a
                  href="https://www.mext.go.jp/en/"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#E15B46] hover:underline"
                >
                  <span>Buka Dokumentasi Resmi MEXT</span>
                  <ExternalLink className="w-3.5 h-3.5" />
                </a>
              </div>
            </div>
          </div>
        </section>

        {/* SECTION 9B: FAQ ACCORDION */}
        <FAQAccordion />

        {/* SECTION 10: FINAL CALL TO ACTION */}
        <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-white via-[#FFF9F6] to-white dark:from-[#0f172a] dark:via-[#131b2e] dark:to-[#0f172a] border border-[#FDBA74]/40 dark:border-slate-800 p-8 sm:p-12 text-center space-y-6 shadow-subtle dark:shadow-none">
          <div className="max-w-2xl mx-auto space-y-3">
            <h3 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white">
              Mulai Otomasi Analisis Nutrisi Sushi Anda Hari Ini
            </h3>
            <p className="text-xs sm:text-base text-slate-600 dark:text-slate-300 leading-relaxed font-normal">
              Platform Computer Vision modern untuk konsumen, pengembang aplikasi diet, dan operasional bisnis kuliner.
            </p>
          </div>

          <div className="flex flex-wrap items-center justify-center gap-4 pt-2">
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl text-sm sm:text-base font-semibold bg-[#E15B46] hover:bg-[#C74431] text-white shadow-subtle active:scale-[0.98] transition-all"
            >
              <span>Coba Sushi AI Studio</span>
              <ArrowRight className="w-4 h-4" />
            </Link>

            <Link
              href="/docs"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl text-sm sm:text-base font-medium border border-slate-300 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 bg-white/60 dark:bg-transparent transition-colors"
            >
              <BookOpen className="w-4 h-4" />
              <span>Baca Dokumentasi & FAQ</span>
            </Link>
          </div>
        </section>
      </PageContainer>

      {/* Shared Site Footer */}
      <SiteFooter />
    </div>
  );
}
