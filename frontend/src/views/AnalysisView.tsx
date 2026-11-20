"use client";

import React from "react";
import {
  AnalysisParameters,
  InferenceAnalyzeResponse,
  HealthResponse,
  ModelInfoResponse,
} from "@/types/api";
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
import {
  Activity,
  Play,
  RotateCcw,
  AlertTriangle,
  Download,
} from "lucide-react";

interface AnalysisViewProps {
  isLoading: boolean;
  selectedFile: File | null;
  previewUrl: string | null;
  parameters: AnalysisParameters;
  result: InferenceAnalyzeResponse | null;
  error: string | null;
  selectedDetectionId: number | null;
  hoveredDetectionId: number | null;
  selectedClassFilter: string;
  backendHealth: HealthResponse | null;
  modelInfo: ModelInfoResponse | null;
  isExportDialogOpen: boolean;
  setIsExportDialogOpen: (open: boolean) => void;
  setFile: (file: File | null) => void;
  updateParameters: (params: Partial<AnalysisParameters>) => void;
  runAnalysis: () => Promise<void>;
  reset: () => void;
  setSelectedDetectionId: (id: number | null) => void;
  setHoveredDetectionId: (id: number | null) => void;
  setSelectedClassFilter: (cls: string) => void;
}

export const AnalysisView: React.FC<AnalysisViewProps> = ({
  isLoading,
  selectedFile,
  previewUrl,
  parameters,
  result,
  error,
  selectedDetectionId,
  hoveredDetectionId,
  selectedClassFilter,
  backendHealth,
  modelInfo,
  isExportDialogOpen,
  setIsExportDialogOpen,
  setFile,
  updateParameters,
  runAnalysis,
  reset,
  setSelectedDetectionId,
  setHoveredDetectionId,
  setSelectedClassFilter,
}) => {
  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Scientific Methodology Notice Banner */}
      <ScientificBanner />

      {/* Scientific Diagnostics & Audit Panel */}
      <ScientificDiagnosticsPanel
        inferenceResult={result}
        healthInfo={backendHealth}
        modelInfo={modelInfo}
      />

      {/* Main Workspace Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Visualizer & Controls (7 Cols on LG) */}
        <section className="lg:col-span-7 space-y-4">
          {/* Visualizer Canvas Area */}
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
            <div className="h-[360px] sm:h-[440px] rounded-2xl border-2 border-dashed border-slate-200 dark:border-slate-800 bg-white dark:bg-[#0f172a]/60 flex flex-col items-center justify-center p-6 text-center text-slate-500 shadow-subtle dark:shadow-none transition-colors">
              <div className="w-16 h-16 rounded-2xl bg-orange-50 dark:bg-slate-800 flex items-center justify-center text-[#E15B46] mb-3">
                <Activity className="w-8 h-8 opacity-75 animate-pulse" />
              </div>
              <p className="text-base font-semibold text-slate-800 dark:text-slate-200">
                Belum ada gambar sushi yang dimuat
              </p>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 max-w-sm">
                Unggah berkas foto piring sushi di bawah atau pilih sampel di tab Dashboard untuk memulai inferensi YOLOv8n dan estimasi kalori B0/B1/B2.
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

          {/* Action Toolbar */}
          <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
            <div className="flex items-center gap-2">
              <Button
                type="button"
                variant="outline"
                size="sm"
                onClick={reset}
                disabled={!selectedFile && !result}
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
                  onClick={() => setIsExportDialogOpen(true)}
                  className="border-[#E15B46]/40 text-[#E15B46] hover:bg-[#FFF1EE] dark:hover:bg-rose-950/40"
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
              className="min-w-[160px] shadow-subtle"
            >
              <Play className="w-4 h-4 mr-1.5 fill-current" />
              Analisis Gambar
            </Button>
          </div>

          {/* Error Notice */}
          {error && (
            <div className="p-4 bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800/80 rounded-2xl text-xs text-rose-700 dark:text-rose-300 flex items-start gap-3 shadow-subtle">
              <AlertTriangle className="w-5 h-5 text-rose-500 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <div className="font-semibold text-rose-800 dark:text-rose-200">
                  Gagal Menjalankan Inferensi
                </div>
                <p>{error}</p>
              </div>
            </div>
          )}

          {/* Execution Warnings */}
          {result?.warnings && result.warnings.length > 0 && (
            <div className="p-3.5 bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800/60 rounded-2xl text-xs text-amber-800 dark:text-amber-300 space-y-1 shadow-subtle">
              <div className="font-semibold flex items-center gap-1.5">
                <AlertTriangle className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                <span>Catatan Diagnostik Inferensi:</span>
              </div>
              <ul className="list-disc pl-5 space-y-0.5 text-amber-900/90 dark:text-amber-200/90 text-[11px]">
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
          isOpen={isExportDialogOpen}
          onClose={() => setIsExportDialogOpen(false)}
          inferenceResponse={result}
          inputImageBlob={selectedFile}
          inputImageFilename={selectedFile.name}
        />
      )}
    </div>
  );
};

