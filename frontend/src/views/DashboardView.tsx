"use client";

import React from "react";
import type { DashboardViewProps } from "@/types";
import { Card, CardContent } from "@/components/ui/Card";

export type { DashboardViewProps };
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { ViewHeader } from "@/components/layout/ViewHeader";
import {
  Cpu,
  Zap,
  Layers,
  Sparkles,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  Activity,
  Image as ImageIcon,
  LayoutDashboard,
} from "lucide-react";
import Image from "next/image";
import { EVALUATION_METRICS } from "@/content/evaluation";

export const DashboardView: React.FC<DashboardViewProps> = ({
  onSelectSample,
  onNavigateToAnalysis,
  isAnalyzingSample = false,
  backendHealth,
  modelInfo,
}) => {
  return (
    <div className="w-full space-y-6 sm:space-y-8 animate-fadeIn">
      {/* Studio View Header */}
      <ViewHeader
        title="Dashboard"
        subtitle="Model summary, test results and sample plates"
        icon={LayoutDashboard}
        badge={backendHealth?.model_loaded ? "Model Ready" : "Standby"}
        actions={
          <Button
            type="button"
            variant="primary"
            size="sm"
            onClick={onNavigateToAnalysis}
            className="gap-2 text-xs"
          >
            Open analysis studio
            <ArrowRight className="w-3.5 h-3.5" />
          </Button>
        }
      />

      {/* Hero / Executive Overview Banner */}
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-white via-[#FFF9F6] to-white dark:from-[#0f172a] dark:via-[#131b2e] dark:to-[#0f172a] border border-[#FDBA74]/30 dark:border-slate-800 p-6 sm:p-8 lg:p-10 shadow-subtle dark:shadow-none">
        <div className="relative z-10 max-w-3xl space-y-4">
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-[#FFF1EE] dark:bg-rose-950/50 text-[#E15B46] dark:text-[#FF7A66] border border-[#FDBA74]/50 dark:border-rose-900/50">
              <Sparkles className="w-3.5 h-3.5" />
              Sushi detection and recipe energy
            </span>
            <Badge
              variant={backendHealth?.model_loaded ? "success" : "danger"}
              size="sm"
            >
              {backendHealth?.model_loaded ? "FastAPI Online" : "FastAPI Standby"}
            </Badge>
          </div>

          <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white leading-tight">
            Sushi AI <span className="text-[#E15B46]">Visualizer Studio</span>
          </h1>

          <p className="text-sm sm:text-base text-slate-600 dark:text-slate-300 leading-relaxed font-normal">
            Detects sushi pieces and links them to reference recipes, using{" "}
            <strong className="text-slate-900 dark:text-white font-semibold">{modelInfo?.model_name || "YOLOv8n E14"}</strong>. The app detects sushi pieces, links each piece to a reference recipe (rice, topping, nori and sauce) and adds up the energy from the data described by{" "}
            <span className="text-slate-900 dark:text-white font-medium">Fukagawa et al. (2022)</span> and{" "}
            <span className="text-slate-900 dark:text-white font-medium">Watanabe and Kawai (2018)</span>.
          </p>

          <div className="flex flex-wrap items-center gap-3 pt-2">
            <Button
              type="button"
              variant="primary"
              size="md"
              onClick={onNavigateToAnalysis}
              className="gap-2 shadow-subtle text-sm"
            >
              Open analysis studio
              <ArrowRight className="w-4 h-4" />
            </Button>
          </div>
        </div>

        {/* Ambient Culinary Graphic Glow */}
        <div className="absolute -right-12 -bottom-16 w-80 h-80 rounded-full bg-gradient-to-tr from-[#E15B46]/10 to-orange-200/20 dark:from-[#E15B46]/5 dark:to-transparent blur-3xl pointer-events-none" />
      </section>

      {/* KPI Benchmark Cards */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-5">
        {/* Metric 1: Architecture */}
        <Card className="hover:border-slate-300 dark:hover:border-slate-700 transition-all">
          <CardContent className="p-5 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-500 dark:text-slate-400">Detector</span>
              <div className="p-2 rounded-xl bg-orange-50 dark:bg-slate-800 text-[#E15B46]">
                <Cpu className="w-4 h-4" />
              </div>
            </div>
            <div className="text-2xl font-bold font-mono text-slate-900 dark:text-white">
              {modelInfo?.architecture || "YOLOv8n"}
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {modelInfo?.active_model_id || "E14_piece_labels"}
            </p>
          </CardContent>
        </Card>

        {/* Metric 2: mAP50 */}
        <Card className="hover:border-slate-300 dark:hover:border-slate-700 transition-all">
          <CardContent className="p-5 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-500 dark:text-slate-400">mAP at IoU 0.50</span>
              <div className="p-2 rounded-xl bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 dark:text-emerald-400">
                <CheckCircle2 className="w-4 h-4" />
              </div>
            </div>
            <div className="text-2xl font-bold font-mono text-slate-900 dark:text-white">
              {EVALUATION_METRICS.overall.map50}%
            </div>
            <p className="text-xs text-emerald-600 dark:text-emerald-400 font-medium">
              Test set of 484 images
            </p>
          </CardContent>
        </Card>

        {/* Metric 3: Latency */}
        <Card className="hover:border-slate-300 dark:hover:border-slate-700 transition-all">
          <CardContent className="p-5 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-500 dark:text-slate-400">Detection time</span>
              <div className="p-2 rounded-xl bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400">
                <Zap className="w-4 h-4" />
              </div>
            </div>
            <div className="text-2xl font-bold font-mono text-slate-900 dark:text-white">
              {EVALUATION_METRICS.overall.warm_gpu_latency_ms} <span className="text-sm font-normal text-slate-400">ms</span>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Median per image on the test computer
            </p>
          </CardContent>
        </Card>

        {/* Metric 4: Classes */}
        <Card className="hover:border-slate-300 dark:hover:border-slate-700 transition-all">
          <CardContent className="p-5 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-medium text-slate-500 dark:text-slate-400">Classes</span>
              <div className="p-2 rounded-xl bg-purple-50 dark:bg-purple-950/40 text-purple-600 dark:text-purple-400">
                <Layers className="w-4 h-4" />
              </div>
            </div>
            <div className="text-2xl font-bold font-mono text-slate-900 dark:text-white">
              16
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              One class for every gunkan
            </p>
          </CardContent>
        </Card>
      </section>

      {/* Quick Sample Showcase Section */}
      <section className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h2 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <ImageIcon className="w-5 h-5 text-[#E15B46]" />
              Try a sample plate
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Pick a photo to run the detector and the energy estimate.
            </p>
          </div>
          <span className="text-xs font-mono text-slate-400">Sample plates</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {/* Sample 1: Golden Plate 0344 */}
          <Card className="overflow-hidden group hover:border-[#E15B46]/40 transition-all">
            <div className="relative h-48 w-full bg-slate-100 dark:bg-slate-900 overflow-hidden">
              <Image
                src="/samples/golden_plate_0344.jpg"
                alt="Sample plate 0344"
                fill
                sizes="(max-width: 768px) 100vw, 50vw"
                className="object-cover group-hover:scale-105 transition-transform duration-300"
              />
              <div className="absolute top-3 left-3">
                <Badge variant="default" size="sm" className="bg-slate-900/80 text-white backdrop-blur-sm">
                  Sample 0344
                </Badge>
              </div>
              <div className="absolute bottom-3 right-3">
                <span className="px-2 py-1 rounded bg-emerald-950/80 text-emerald-300 text-[10px] font-mono border border-emerald-700/60 backdrop-blur-sm">
                  Test set
                </span>
              </div>
            </div>

            <CardContent className="p-5 space-y-4">
              <div className="space-y-1.5">
                <h3 className="font-bold text-slate-900 dark:text-white text-base">
                  Mixed plate with nigiri, maki and gunkan
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                  One plate from the test set with several sushi classes.
                </p>
              </div>

              <div className="flex items-center justify-between pt-2 border-t border-slate-100 dark:border-slate-800">
                <div className="text-xs font-mono text-slate-500">
                  JPG, 50.5 KB
                </div>
                <Button
                  type="button"
                  variant="primary"
                  size="sm"
                  isLoading={isAnalyzingSample}
                  onClick={() =>
                    onSelectSample(
                      "/samples/golden_plate_0344.jpg",
                      "sample_golden_plate_0344.jpg"
                    )
                  }
                  className="gap-1.5"
                >
                  <Activity className="w-3.5 h-3.5" />
                  Analyze this plate
                </Button>
              </div>
            </CardContent>
          </Card>

          {/* Sample 2: Multi-Nigiri 0350 */}
          <Card className="overflow-hidden group hover:border-[#E15B46]/40 transition-all">
            <div className="relative h-48 w-full bg-slate-100 dark:bg-slate-900 overflow-hidden">
              <Image
                src="/samples/multi_nigiri_0350.jpg"
                alt="Sample plate 0350"
                fill
                sizes="(max-width: 768px) 100vw, 50vw"
                className="object-cover group-hover:scale-105 transition-transform duration-300"
              />
              <div className="absolute top-3 left-3">
                <Badge variant="default" size="sm" className="bg-slate-900/80 text-white backdrop-blur-sm">
                  Sample 0350
                </Badge>
              </div>
              <div className="absolute bottom-3 right-3">
                <span className="px-2 py-1 rounded bg-sky-950/80 text-sky-300 text-[10px] font-mono border border-sky-700/60 backdrop-blur-sm">
                  Several classes
                </span>
              </div>
            </div>

            <CardContent className="p-5 space-y-4">
              <div className="space-y-1.5">
                <h3 className="font-bold text-slate-900 dark:text-white text-base">
                  Mixed plate with several pieces
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                  A second plate from the same session, with a different arrangement.
                </p>
              </div>

              <div className="flex items-center justify-between pt-2 border-t border-slate-100 dark:border-slate-800">
                <div className="text-xs font-mono text-slate-500">
                  JPG, 52.6 KB
                </div>
                <Button
                  type="button"
                  variant="primary"
                  size="sm"
                  isLoading={isAnalyzingSample}
                  onClick={() =>
                    onSelectSample(
                      "/samples/multi_nigiri_0350.jpg",
                      "sample_multi_nigiri_0350.jpg"
                    )
                  }
                  className="gap-1.5"
                >
                  <Activity className="w-3.5 h-3.5" />
                  Analyze this plate
                </Button>
              </div>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* Nutrition Calculation Framework Card */}
      <section className="space-y-4">
        <h2 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <BookOpen className="w-5 h-5 text-[#E15B46]" />
          How the energy is calculated
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Card>
            <CardContent className="p-5 space-y-2">
              <div className="w-8 h-8 rounded-lg bg-orange-50 dark:bg-rose-950/40 text-[#E15B46] flex items-center justify-center font-bold text-xs">
                01
              </div>
              <h3 className="font-semibold text-slate-900 dark:text-white text-sm">
                Detect the pieces
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                YOLOv8n finds each piece in one pass. Boxes below the confidence threshold are dropped, and non-maximum suppression removes duplicates.
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-5 space-y-2">
              <div className="w-8 h-8 rounded-lg bg-emerald-50 dark:bg-emerald-950/40 text-emerald-600 dark:text-emerald-400 flex items-center justify-center font-bold text-xs">
                02
              </div>
              <h3 className="font-semibold text-slate-900 dark:text-white text-sm">
                Link each piece to a recipe
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                Each class has a reference portion of rice, topping, nori and sauce. A gunkan has only rice and nori, because its topping is not identified.
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-5 space-y-2">
              <div className="w-8 h-8 rounded-lg bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center font-bold text-xs">
                03
              </div>
              <h3 className="font-semibold text-slate-900 dark:text-white text-sm">
                Add up the energy (B2)
              </h3>
              <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                B2 sums the energy of the components. B1 expresses the same recipe as an energy density, so both give the same total within rounding.
              </p>
            </CardContent>
          </Card>
        </div>
      </section>
    </div>
  );
};
