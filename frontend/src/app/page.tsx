"use client";

import React from "react";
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
import { useBackendMetadata } from "@/hooks/useBackendMetadata";
import { EVALUATION_METRICS } from "@/content/evaluation";
import {
  ArrowRight,
  BookOpen,
  Award,
  Zap,
  TrendingUp,
  CheckCircle2,
} from "lucide-react";

export default function HomePage() {
  const { health: backendHealth, isLoading: isHealthChecking } = useBackendMetadata();

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#060913] text-slate-800 dark:text-slate-100 transition-colors font-sans antialiased">
      {/* Shared Site Header */}
      <SiteHeader
        backendHealth={backendHealth}
        isHealthChecking={isHealthChecking}
      />

      <main>
        {/* SECTION 1: HERO (Seamless borderless hero banner) */}
        <div className="w-full mx-auto px-4 sm:px-6 lg:px-8 xl:px-12">
          <HeroSection />
        </div>

        {/* Subsequent Editorial Content */}
        <PageContainer className="pt-2 sm:pt-6">
          {/* SECTION 2: WHY SUSHI AI / VALUE PROPOSITION */}
          <section id="why-sushi-ai" className="space-y-8 scroll-mt-28">
          <SectionHeading
            badge="Why Sushi AI"
            title="Sushi records you can trace back to a recipe"
            description="The app counts the pieces on a plate and links each one to a reference recipe. You can see where each energy value comes from."
          />

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-3">
              <div className="w-8 h-8 rounded-xl bg-orange-50 dark:bg-slate-800 text-[#E15B46] flex items-center justify-center font-bold text-xs font-mono">
                01
              </div>
              <h3 className="font-bold text-slate-900 dark:text-white text-base">
                Energy differs between classes
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                An aburi salmon nigiri with mayonnaise has 82 kcal in the reference table. A kappa maki has 19 kcal. A record needs the class of each piece, not only the number of pieces.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-3">
              <div className="w-8 h-8 rounded-xl bg-emerald-50 dark:bg-slate-800 text-emerald-600 dark:text-emerald-400 flex items-center justify-center font-bold text-xs font-mono">
                02
              </div>
              <h3 className="font-bold text-slate-900 dark:text-white text-base">
                Several pieces in one photo
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                YOLOv8n detects 16 sushi classes in a single photo and marks each piece with a box, a class and a confidence score.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-3">
              <div className="w-8 h-8 rounded-xl bg-purple-50 dark:bg-slate-800 text-purple-600 dark:text-purple-400 flex items-center justify-center font-bold text-xs font-mono">
                03
              </div>
              <h3 className="font-bold text-slate-900 dark:text-white text-base">
                Visible recipe components
              </h3>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Each result lists the weight of rice, topping, nori and sauce, with the reference entry behind the energy value.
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
            badge="Energy data"
            title="Energy from published food composition data"
            description="The energy is a recipe calculation. The app does not weigh the food or measure its nutrients."
          />

          <div className="p-6 sm:p-8 rounded-3xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-6">
            <div className="flex items-center gap-2.5 text-slate-900 dark:text-white font-bold text-base sm:text-lg">
              <div className="w-8 h-8 rounded-xl bg-emerald-50 dark:bg-emerald-950/50 text-emerald-600 dark:text-emerald-400 flex items-center justify-center">
                <CheckCircle2 className="w-5 h-5" />
              </div>
              <span>How the energy is calculated</span>
            </div>

            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
              Each detected class is linked to one reference recipe. The weights of rice, topping, nori and sauce are multiplied by the energy per 100 g from the databases described by <strong className="text-slate-900 dark:text-white font-semibold">Fukagawa et al. (2022)</strong> and <strong className="text-slate-900 dark:text-white font-semibold">Watanabe and Kawai (2018)</strong>. A gunkan can carry any topping, so its value covers only the rice and nori.
            </p>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-2">
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-1">
                <div className="text-[10px] uppercase font-bold text-slate-500">Detection</div>
                <div className="text-xs sm:text-sm font-semibold text-emerald-600 dark:text-emerald-400">
                  YOLOv8n E14, {EVALUATION_METRICS.overall.map50}% test mAP50
                </div>
                <p className="text-[11px] text-slate-500">16 sushi classes</p>
              </div>
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-1">
                <div className="text-[10px] uppercase font-bold text-slate-500">Recipe</div>
                <div className="text-xs sm:text-sm font-semibold text-amber-600 dark:text-amber-400">
                  Reference portion
                </div>
                <p className="text-[11px] text-slate-500">Rice, topping, nori and sauce</p>
              </div>
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 space-y-1">
                <div className="text-[10px] uppercase font-bold text-slate-500">Energy</div>
                <div className="text-xs sm:text-sm font-semibold text-sky-600 dark:text-sky-400">
                  Sum of the components
                </div>
                <p className="text-[11px] text-slate-500">Energy per 100 g from published data</p>
              </div>
            </div>
          </div>
        </section>

        {/* SECTION 8: AI PERFORMANCE & BENCHMARK */}
        <section id="ai-performance" className="space-y-8 scroll-mt-24 pt-6">
          <SectionHeading
            badge="Test results"
            title="Results of the active detector"
            description="Measured on 484 test images. The photos come from the same sources as the training images, so results on other plates may be lower."
          />

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>mAP at IoU 0.50</span>
                <Award className="w-4 h-4 text-emerald-500" />
              </div>
              <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
                {EVALUATION_METRICS.overall.map50}%
              </div>
              <p className="text-xs text-emerald-600 dark:text-emerald-400 font-medium">
                Mean over 16 classes
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Precision</span>
                <CheckCircle2 className="w-4 h-4 text-sky-500" />
              </div>
              <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
                {EVALUATION_METRICS.overall.precision}%
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Share of detections that were correct
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Recall</span>
                <TrendingUp className="w-4 h-4 text-purple-500" />
              </div>
              <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
                {EVALUATION_METRICS.overall.recall}%
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Share of annotated pieces that were found
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none space-y-2">
              <div className="flex items-center justify-between text-xs text-slate-500">
                <span>Detection time</span>
                <Zap className="w-4 h-4 text-amber-500" />
              </div>
              <div className="text-3xl font-mono font-bold text-slate-900 dark:text-white">
                {EVALUATION_METRICS.overall.warm_gpu_latency_ms} <span className="text-sm font-normal text-slate-400">ms</span>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Median per image on the test computer
              </p>
            </div>
          </div>
        </section>

        {/* SECTION 9: REFERENCES & DATA PROVENANCE */}
        <section id="references" className="space-y-8 scroll-mt-24 pt-6">
          <SectionHeading
            badge="References"
            title="Where the energy values come from"
            description="The energy per 100 g comes from two food composition databases. These journal articles describe them."
          />

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3 shadow-subtle dark:shadow-none">
              <div className="flex items-center justify-between">
                <span className="font-bold text-slate-900 dark:text-white text-base">
                  Fukagawa et al. (2022)
                </span>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-blue-50 dark:bg-blue-950/50 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-800">
                  American Journal of Clinical Nutrition
                </span>
              </div>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Used for rice, seafood, egg, vegetables and mayonnaise.
              </p>
            </div>

            <div className="p-6 rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 space-y-3 shadow-subtle dark:shadow-none">
              <div className="flex items-center justify-between">
                <span className="font-bold text-slate-900 dark:text-white text-base">
                  Watanabe and Kawai (2018)
                </span>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-50 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
                  Food Chemistry
                </span>
              </div>
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
                Used for roasted nori.
              </p>
            </div>
          </div>
        </section>

        {/* SECTION 9B: FAQ ACCORDION */}
        <FAQAccordion />

        {/* SECTION 10: FINAL CALL TO ACTION */}
        <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-white via-[#FFF9F6] to-white dark:from-[#0f172a] dark:via-[#131b2e] dark:to-[#0f172a] border border-[#FDBA74]/40 dark:border-slate-800 p-8 sm:p-12 text-center space-y-6 shadow-subtle dark:shadow-none">
          <div className="max-w-2xl mx-auto space-y-3">
            <h3 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white">
              Analyze your first plate
            </h3>
            <p className="text-xs sm:text-base text-slate-600 dark:text-slate-300 leading-relaxed font-normal">
              Upload a photo and review the detected pieces and their recipe energy.
            </p>
          </div>

          <div className="flex flex-wrap items-center justify-center gap-4 pt-2">
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl text-sm sm:text-base font-semibold bg-[#E15B46] hover:bg-[#C74431] text-white shadow-subtle active:scale-[0.98] transition-all"
            >
              <span>Open the studio</span>
              <ArrowRight className="w-4 h-4" />
            </Link>

            <Link
              href="/docs"
              className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl text-sm sm:text-base font-medium border border-slate-300 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-700 dark:text-slate-200 bg-white/60 dark:bg-transparent transition-colors"
            >
              <BookOpen className="w-4 h-4" />
              <span>Read the documentation</span>
            </Link>
          </div>
        </section>
      </PageContainer>
      </main>

      {/* Shared Site Footer */}
      <SiteFooter />
    </div>
  );
}
