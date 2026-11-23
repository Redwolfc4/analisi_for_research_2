"use client";

import React from "react";
import type { AnalysisViewProps } from "@/types";

export type { AnalysisViewProps };
import { ImageDropzone } from "@/components/controls/ImageDropzone";
import { ViewHeader } from "@/components/layout/ViewHeader";
import { SushiCanvasVisualizer } from "@/components/visualizer/SushiCanvasVisualizer";
import { PlateSummaryCard } from "@/components/plate/PlateSummaryCard";
import { PlateBreakdownTable } from "@/components/plate/PlateBreakdownTable";
import { BaselineComparisonCard } from "@/components/plate/BaselineComparisonCard";
import { EnergyDistributionBar } from "@/components/plate/EnergyDistributionBar";
import { IngredientDeconstructionSummary } from "@/components/plate/IngredientDeconstructionSummary";

import { ScientificDiagnosticsPanel } from "@/components/scientific/ScientificDiagnosticsPanel";
import { ExportExperimentDialog } from "@/components/export/ExportExperimentDialog";
import { useStudioStore } from "@/stores/useStudioStore";
import { Button } from "@/components/ui/Button";
import { Alert, AlertTitle, AlertDescription } from "@/components/ui/Alert";
import { EmptyState } from "@/components/ui/EmptyState";
import {
  Activity,
  RotateCcw,
  Download,
  Microscope,
  Loader2,
} from "lucide-react";

export const AnalysisView: React.FC<AnalysisViewProps> = ({
  isLoading,
  selectedFile,
  previewUrl,
  parameters,
  result,
  error,
  backendHealth,
  modelInfo,
  setFile,
  updateParameters: _updateParameters,
  runAnalysis,
  reset,
  selectedDetectionId,
  hoveredDetectionId,
  selectedClassFilter,
  setSelectedDetectionId,
  setHoveredDetectionId,
  setSelectedClassFilter,
  isExportDialogOpen,
  setIsExportDialogOpen,
}) => {
  // Zustand fallback for UI selection and export dialog
  const storeSelectedId = useStudioStore((s) => s.selectedDetectionId);
  const storeHoveredId = useStudioStore((s) => s.hoveredDetectionId);
  const storeClassFilter = useStudioStore((s) => s.selectedClassFilter);
  const storeSetSelectedId = useStudioStore((s) => s.setSelectedDetectionId);
  const storeSetHoveredId = useStudioStore((s) => s.setHoveredDetectionId);
  const storeSetClassFilter = useStudioStore((s) => s.setSelectedClassFilter);
  const storeIsExportOpen = useStudioStore((s) => s.isExportDialogOpen);
  const storeSetIsExportOpen = useStudioStore((s) => s.setIsExportDialogOpen);

  const activeSelectedId =
    selectedDetectionId !== undefined ? selectedDetectionId : storeSelectedId;
  const activeHoveredId =
    hoveredDetectionId !== undefined ? hoveredDetectionId : storeHoveredId;
  const activeClassFilter =
    selectedClassFilter !== undefined ? selectedClassFilter : storeClassFilter;
  const activeSetSelectedId = setSelectedDetectionId || storeSetSelectedId;
  const activeSetHoveredId = setHoveredDetectionId || storeSetHoveredId;
  const activeSetClassFilter = setSelectedClassFilter || storeSetClassFilter;
  const activeIsExportOpen =
    isExportDialogOpen !== undefined ? isExportDialogOpen : storeIsExportOpen;
  const activeSetIsExportOpen = setIsExportDialogOpen || storeSetIsExportOpen;
  return (
    <div className="w-full space-y-6 animate-fadeIn">
      {/* Studio View Header with Actions at Top-Right */}
      <ViewHeader
        title="Analysis Studio"
        subtitle="Visualizer deteksi sushi real-time & estimasi kalori otomatis"
        icon={Microscope}
        badge="Unified 20-Class · Auto-AI ⚡"
        actions={
          <div className="flex items-center gap-2">
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={reset}
              disabled={isLoading || (!selectedFile && !result)}
              className="text-slate-600 dark:text-slate-400"
            >
              <RotateCcw className="w-4 h-4 mr-1.5" />
              Reset
            </Button>

            {result && selectedFile && (
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={() => activeSetIsExportOpen(true)}
                className="border-[#E15B46]/40 text-[#E15B46] hover:bg-[#FFF1EE] dark:hover:bg-rose-950/40"
              >
                <Download className="w-4 h-4 mr-1.5" />
                Ekspor Hasil Deteksi
              </Button>
            )}
          </div>
        }
      />

      {/* Scientific Diagnostics & Audit Panel */}
      <ScientificDiagnosticsPanel
        inferenceResult={result}
        healthInfo={backendHealth}
        modelInfo={modelInfo}
      />

      {/* Main Workspace Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start w-full">
        {/* Left Column: Visualizer & Controls (7 Cols on LG) */}
        <section className="lg:col-span-7 space-y-6 w-full min-w-0">
          {/* Visualizer Canvas Area */}
          {previewUrl ? (
            <SushiCanvasVisualizer
              imageUrl={previewUrl}
              detections={result?.detections || []}
              metadata={result?.image_metadata}
              selectedDetectionId={activeSelectedId}
              hoveredDetectionId={activeHoveredId}
              onSelectDetection={activeSetSelectedId}
              onHoverDetection={activeSetHoveredId}
              selectedClassFilter={activeClassFilter}
              onClassFilterChange={activeSetClassFilter}
              isLoading={isLoading}
            />
          ) : (
            <EmptyState
              icon={Activity}
              title="Belum ada gambar sushi yang dimuat"
              description="Unggah berkas foto piring sushi di bawah atau pilih sampel di tab Dashboard untuk memulai inferensi YOLOv8n dan estimasi kalori B0/B1/B2."
              className="h-[360px] sm:h-[440px] rounded-2xl border-2 border-dashed border-slate-200 dark:border-slate-800 bg-white dark:bg-[#0f172a]/60 shadow-subtle dark:shadow-none"
            />
          )}

          {/* Dropzone & File Input */}
          <ImageDropzone
            selectedFile={selectedFile}
            previewUrl={previewUrl}
            onFileSelect={setFile}
            disabled={isLoading}
          />

          {/* Error Notice */}
          {error && (
            <Alert variant="destructive" className="rounded-2xl p-4 shadow-subtle flex-row justify-between items-center">
              <div>
                <AlertTitle className="font-semibold text-xs text-rose-800 dark:text-rose-200">
                  Gagal Menjalankan Inferensi
                </AlertTitle>
                <AlertDescription className="mt-1">{error}</AlertDescription>
              </div>
              {selectedFile && (
                <Button
                  type="button"
                  variant="outline"
                  size="sm"
                  onClick={runAnalysis}
                  isLoading={isLoading}
                  className="shrink-0 text-xs text-rose-700 border-rose-300 dark:border-rose-800 hover:bg-rose-100 dark:hover:bg-rose-900/40"
                >
                  Coba Lagi
                </Button>
              )}
            </Alert>
          )}

          {/* Execution Warnings */}
          {result?.warnings && result.warnings.length > 0 && (
            <Alert variant="warning" className="rounded-2xl p-3.5 shadow-subtle">
              <AlertTitle className="font-semibold text-xs">Catatan Diagnostik Inferensi:</AlertTitle>
              <AlertDescription>
                <ul className="list-disc pl-5 space-y-0.5 text-amber-900/90 dark:text-amber-200/90 text-[11px] mt-1">
                  {result.warnings.map((w, idx) => (
                    <li key={idx}>{w}</li>
                  ))}
                </ul>
              </AlertDescription>
            </Alert>
          )}
        </section>

        {/* Right Column: Calorie Dashboard & Breakdown (5 Cols on LG) */}
        <section className="lg:col-span-5 space-y-6 w-full min-w-0">
          {isLoading ? (
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#0f172a]/60 p-8 text-center space-y-4 shadow-subtle dark:shadow-none transition-colors">
              <div className="w-14 h-14 rounded-2xl bg-[#FFF1EE] dark:bg-rose-950/40 flex items-center justify-center mx-auto text-[#E15B46]">
                <Activity className="w-7 h-7 animate-pulse text-[#E15B46]" />
              </div>
              <div className="space-y-1.5">
                <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-200 flex items-center justify-center gap-2">
                  <Loader2 className="w-4 h-4 text-[#E15B46] animate-spin" />
                  <span>Memproses Dekonstruksi Nutrisi...</span>
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 max-w-xs mx-auto leading-relaxed">
                  Menghitung estimasi kalori B0/B1/B2, asosiasi spasial anti-double counting, dan pembagian makronutrisi dari bounding box.
                </p>
              </div>
            </div>
          ) : result ? (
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
                selectedDetectionId={activeSelectedId}
                hoveredDetectionId={activeHoveredId}
                onSelectDetection={activeSetSelectedId}
                onHoverDetection={activeSetHoveredId}
                selectedClassFilter={activeClassFilter}
              />
            </>
          ) : (
            <div className="rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#0f172a]/40 p-8 text-center text-slate-500 space-y-4 shadow-subtle dark:shadow-none transition-colors">
              <div className="w-14 h-14 rounded-2xl bg-slate-100 dark:bg-slate-800/60 flex items-center justify-center mx-auto text-[#E15B46]">
                <Activity className="w-7 h-7 opacity-50" />
              </div>
              <div className="space-y-1.5">
                <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-200">
                  Menunggu Eksekusi Inferensi
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 max-w-xs mx-auto leading-relaxed">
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
          isOpen={activeIsExportOpen}
          onClose={() => activeSetIsExportOpen(false)}
          inferenceResponse={result}
          inputImageBlob={selectedFile}
          inputImageFilename={selectedFile.name}
        />
      )}
    </div>
  );
};

