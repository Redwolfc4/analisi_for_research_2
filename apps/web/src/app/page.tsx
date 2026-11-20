"use client";

import React, { useState, useEffect } from "react";
import { useSushiInference } from "@/hooks/useSushiInference";
import { apiClient } from "@/lib/api-client";
import { HealthResponse, ModelInfoResponse } from "@/types/api";
import { ImageDropzone } from "@/components/controls/ImageDropzone";
import { ParameterControlDrawer } from "@/components/controls/ParameterControlDrawer";
import { SushiCanvasVisualizer } from "@/components/visualizer/SushiCanvasVisualizer";
import { PlateSummaryCard } from "@/components/plate/PlateSummaryCard";
import { PlateBreakdownTable } from "@/components/plate/PlateBreakdownTable";
import { BaselineComparisonCard } from "@/components/plate/BaselineComparisonCard";
import { EnergyDistributionBar } from "@/components/plate/EnergyDistributionBar";
import { IngredientDeconstructionSummary } from "@/components/plate/IngredientDeconstructionSummary";
import { ScientificBanner } from "@/components/scientific/ScientificBanner";
import { ScientificDiagnosticsPanel } from "@/components/scientific/ScientificDiagnosticsPanel";
import { ExportExperimentDialog } from "@/components/export/ExportExperimentDialog";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import {
  UtensilsCrossed,
  Activity,
  Play,
  RotateCcw,
  AlertTriangle,
  Server,
  Download,
} from "lucide-react";

export default function SushiAiStudioPage() {
  const {
    isLoading,
    selectedFile,
    previewUrl,
    parameters,
    result,
    error,
    selectedDetectionId,
    hoveredDetectionId,
    selectedClassFilter,
    setFile,
    updateParameters,
    runAnalysis,
    reset,
    setSelectedDetectionId,
    setHoveredDetectionId,
    setSelectedClassFilter,
  } = useSushiInference();

  const [backendHealth, setBackendHealth] = useState<HealthResponse | null>(null);
  const [modelInfo, setModelInfo] = useState<ModelInfoResponse | null>(null);
  const [isHealthChecking, setIsHealthChecking] = useState(false);
  const [isExportDialogOpen, setIsExportDialogOpen] = useState(false);

  // Poll backend health & model info on initial load
  useEffect(() => {
    let isMounted = true;
    const initBackend = async () => {
      setIsHealthChecking(true);
      try {
        const [health, info] = await Promise.allSettled([
          apiClient.checkHealth(),
          apiClient.getModelInfo(),
        ]);

        if (isMounted) {
          if (health.status === "fulfilled") setBackendHealth(health.value);
          if (info.status === "fulfilled") setModelInfo(info.value);
        }
      } catch {
        if (isMounted) {
          setBackendHealth(null);
          setModelInfo(null);
        }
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
    <main className="min-h-screen bg-slate-950 text-slate-100 p-4 sm:p-6 lg:p-8">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header Bar */}
        <header className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-800 gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded bg-sky-950 border border-sky-800 text-sky-400">
                <UtensilsCrossed className="w-5 h-5" />
              </div>
              <h1 className="text-xl font-bold tracking-tight text-white">
                Sushi AI <span className="text-sky-400 font-mono text-sm font-normal">Visualizer Studio</span>
              </h1>
              <Badge variant="outline" size="sm">
                YOLOv8n E2 Stage 2
              </Badge>
            </div>
            <p className="text-xs text-slate-400">
              Sistem Penelitian Deteksi Bertingkat & Estimasi Porsi Kalori Berbasis Referensi (Jurnal JOUTICA)
            </p>
          </div>

          {/* Backend Status Indicator */}
          <div className="flex items-center gap-2 text-xs font-mono">
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded bg-slate-900 border border-slate-800">
              <Server className="w-3.5 h-3.5 text-slate-400" />
              <span className="text-slate-400">FastAPI:</span>
              {backendHealth?.model_loaded ? (
                <span className="flex items-center gap-1 text-emerald-400">
                  <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                  ONLINE ({backendHealth.device.toUpperCase()})
                </span>
              ) : (
                <span className="flex items-center gap-1 text-rose-400">
                  <span className="w-2 h-2 rounded-full bg-rose-500" />
                  {isHealthChecking ? "MEMERIKSA..." : "OFFLINE"}
                </span>
              )}
            </div>
          </div>
        </header>

        {/* Scientific Methodology Notice */}
        <ScientificBanner />

        {/* Scientific Diagnostics Panel (Collapsible) */}
        <ScientificDiagnosticsPanel
          inferenceResult={result}
          healthInfo={backendHealth}
          modelInfo={modelInfo}
        />

        {/* Main Workspace Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left Column: Visualizer & Controls (7 Cols on LG) */}
          <section className="lg:col-span-7 space-y-4">
            {/* Visualizer Area */}
            {previewUrl ? (
              <SushiCanvasVisualizer
                imageUrl={previewUrl}
                detections={result?.detections || []}
                metadata={result?.image_metadata}
                selectedDetectionId={selectedDetectionId}
                hoveredDetectionId={hoveredDetectionId}
                onSelectDetection={setSelectedDetectionId}
                onHoverDetection={setHoveredDetectionId}
                selectedClassFilter={selectedClassFilter}
                onClassFilterChange={setSelectedClassFilter}
              />
            ) : (
              <div className="h-[360px] sm:h-[440px] rounded-lg border-2 border-dashed border-slate-800 bg-slate-900/30 flex flex-col items-center justify-center p-6 text-center text-slate-500">
                <Activity className="w-10 h-10 mb-2 opacity-40 text-sky-400" />
                <p className="text-sm font-medium text-slate-300">
                  Belum ada gambar sushi yang dimuat
                </p>
                <p className="text-xs text-slate-500 mt-1 max-w-sm">
                  Unggah berkas foto piring sushi di bawah untuk memulai deteksi objek YOLOv8n dan estimasi baseline kalori.
                </p>
              </div>
            )}

            {/* Dropzone & File Input */}
            <ImageDropzone
              selectedFile={selectedFile}
              previewUrl={previewUrl}
              onFileSelect={setFile}
              disabled={isLoading}
            />

            {/* Parameter Drawer */}
            <ParameterControlDrawer
              parameters={parameters}
              onChange={updateParameters}
              disabled={isLoading}
            />

            {/* Action Bar */}
            <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
              <div className="flex items-center gap-2">
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={reset}
                  disabled={!selectedFile && !result}
                  className="text-slate-400"
                >
                  <RotateCcw className="w-4 h-4 mr-1.5" />
                  Reset
                </Button>

                {result && selectedFile && (
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={() => setIsExportDialogOpen(true)}
                    className="border-sky-700/60 text-sky-300 hover:bg-sky-950/60"
                  >
                    <Download className="w-4 h-4 mr-1.5" />
                    Ekspor Riset (JOUTICA)
                  </Button>
                )}
              </div>

              <Button
                type="button"
                variant="primary"
                size="md"
                onClick={runAnalysis}
                isLoading={isLoading}
                disabled={!selectedFile}
                className="min-w-[160px]"
              >
                <Play className="w-4 h-4 mr-1.5 fill-current" />
                Analisis Gambar
              </Button>
            </div>

            {/* Error Message Box */}
            {error && (
              <div className="p-4 bg-rose-950/40 border border-rose-800/80 rounded-lg text-xs text-rose-300 flex items-start gap-3">
                <AlertTriangle className="w-5 h-5 text-rose-400 shrink-0 mt-0.5" />
                <div className="space-y-1">
                  <div className="font-semibold text-rose-200">
                    Gagal Menjalankan Inferensi
                  </div>
                  <p>{error}</p>
                </div>
              </div>
            )}

            {/* Execution Warnings */}
            {result?.warnings && result.warnings.length > 0 && (
              <div className="p-3 bg-amber-950/30 border border-amber-800/60 rounded-lg text-xs text-amber-300 space-y-1">
                <div className="font-semibold flex items-center gap-1.5">
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                  <span>Catatan Diagnostik Inferensi:</span>
                </div>
                <ul className="list-disc pl-5 space-y-0.5 text-amber-200/90 text-[11px]">
                  {result.warnings.map((w, idx) => (
                    <li key={idx}>{w}</li>
                  ))}
                </ul>
              </div>
            )}
          </section>

          {/* Right Column: Calorie Dashboard & Breakdown (5 Cols on LG) */}
          <section className="lg:col-span-5 space-y-4">
            {result ? (
              <>
                {/* Plate Summary */}
                <PlateSummaryCard
                  summary={result.summary}
                  baselineMethod={parameters.baselineMethod}
                  latencyMs={result.image_metadata.inference_time_ms}
                />

                {/* Energy Distribution Bar */}
                <EnergyDistributionBar
                  detections={result.detections}
                  totalEstimatedKcal={result.summary.total_estimated_kcal}
                />

                {/* Ingredient Deconstruction Summary (Formula B2) */}
                <IngredientDeconstructionSummary
                  detections={result.detections}
                />

                {/* Baseline Comparison Card */}
                <BaselineComparisonCard
                  comparison={result.baseline_comparison}
                />

                {/* Breakdown List with Bidirectional Sync */}
                <PlateBreakdownTable
                  detections={result.detections}
                  selectedDetectionId={selectedDetectionId}
                  hoveredDetectionId={hoveredDetectionId}
                  onSelectDetection={setSelectedDetectionId}
                  onHoverDetection={setHoveredDetectionId}
                  selectedClassFilter={selectedClassFilter}
                />
              </>
            ) : (
              <div className="rounded-lg border border-slate-800 bg-slate-900/40 p-8 text-center text-slate-500 space-y-3">
                <div className="w-12 h-12 rounded-full bg-slate-800/60 flex items-center justify-center mx-auto text-slate-400">
                  <UtensilsCrossed className="w-6 h-6 opacity-40 text-sky-400" />
                </div>
                <div className="space-y-1">
                  <h3 className="text-sm font-semibold text-slate-300">
                    Menunggu Eksekusi Inferensi
                  </h3>
                  <p className="text-xs text-slate-500 max-w-xs mx-auto">
                    Pilih gambar sushi dan klik &quot;Analisis Gambar&quot; untuk melihat deteksi bounding box, estimasi gramasi referensi, dan perbandingan baseline kalori B0/B1/B2.
                  </p>
                </div>
              </div>
            )}
          </section>
        </div>

        {/* Scientific Export Dialog */}
        {result && selectedFile && (
          <ExportExperimentDialog
            isOpen={isExportDialogOpen}
            onClose={() => setIsExportDialogOpen(false)}
            inferenceResponse={result}
            inputImageBlob={selectedFile}
            inputImageFilename={selectedFile.name}
          />
        )}
      </div>
    </main>
  );
}
