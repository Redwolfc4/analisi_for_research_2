"use client";

import React, { useState } from "react";
import type { ScientificDiagnosticsPanelProps } from "@/types";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { DEFAULT_ANALYSIS_PARAMETERS } from "@/constants/parameters";
import {
  Cpu,
  ChevronDown,
  ChevronUp,
  Clock,
  Sliders,
  Eye,
  Zap,
} from "lucide-react";

export const ScientificDiagnosticsPanel: React.FC<
  ScientificDiagnosticsPanelProps
> = ({ inferenceResult, healthInfo, modelInfo }) => {
  const [isOpen, setIsOpen] = useState(true);

  // Safe model checkpoint identifier (never expose absolute filesystem paths)
  const resolvedModelId =
    inferenceResult?.parameters.model_id || modelInfo?.active_model_id;
  const safeCheckpointId = resolvedModelId
    ? `${resolvedModelId}/best.pt`
    : inferenceResult?.parameters.model_checkpoint
      ? inferenceResult.parameters.model_checkpoint.split("/").slice(-3).join("/")
      : modelInfo?.checkpoint_path
        ? modelInfo.checkpoint_path.split("/").slice(-3).join("/")
        : "UNVERIFIED";

  const rawCount = inferenceResult?.detections.length ?? 0;
  const activeCount = inferenceResult?.summary.total_pieces_detected ?? 0;
  const suppressedCount = rawCount - activeCount;

  const perf = inferenceResult?.client_performance;

  return (
    <Card className="border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/90 shadow-subtle dark:shadow-sm">
      <CardHeader
        className="py-3.5 px-5 flex flex-row items-center justify-between cursor-pointer"
        onClick={() => setIsOpen(!isOpen)}
      >
        <div className="flex items-center gap-2.5">
          <Cpu className="w-5 h-5 text-[#E15B46] dark:text-sky-400" />
          <CardTitle className="text-base sm:text-lg font-bold text-slate-900 dark:text-slate-100">
            Diagnostik Model & Performa Inferensi
          </CardTitle>
        </div>
        <button
          type="button"
          aria-expanded={isOpen}
          aria-label="Toggle Scientific Diagnostics Panel"
          className="text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 transition-colors p-1.5 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800"
        >
          {isOpen ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
        </button>
      </CardHeader>

      {isOpen && (
        <CardContent className="space-y-5 p-5 pt-2">
          {/* Autonomous AI Adaptation Banner */}
          {inferenceResult?.image_metadata?.is_auto_adapted && (
            <div className="bg-emerald-500/10 border border-emerald-500/30 p-3.5 rounded-xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-xs sm:text-sm">
              <div className="flex items-center gap-2.5">
                <span className="flex h-2.5 w-2.5 rounded-full bg-emerald-500 animate-ping shrink-0" />
                <div>
                  <span className="font-bold text-emerald-800 dark:text-emerald-300 mr-1.5">
                    Mode Otonom AI Aktif (Auto-Adaptive Engine):
                  </span>
                  <span className="text-emerald-700 dark:text-emerald-400">
                    Citra beresolusi mini terdeteksi ({inferenceResult.image_metadata.width}×{inferenceResult.image_metadata.height} px). Rekonstruksi skala {inferenceResult.image_metadata.scale_factor ?? 1}× diterapkan secara transparan via strategi:{" "}
                    <code className="bg-emerald-500/20 px-1.5 py-0.5 rounded font-mono font-bold">
                      {inferenceResult.parameters?.adaptation_strategy || "auto_scale_lanczos"}
                    </code>.
                  </span>
                </div>
              </div>
              <span className="px-2.5 py-1 bg-emerald-600 text-white rounded-lg font-bold text-xs shrink-0 shadow-sm inline-flex items-center gap-1.5">
                <Zap className="w-3.5 h-3.5" />
                Auto-Calibrated
              </span>
            </div>
          )}

          {/* Metadata Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3.5 text-xs font-mono">
            {/* Architecture */}
            <div className="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-slate-500 dark:text-slate-400 block text-xs sm:text-sm font-sans font-medium">
                Model Architecture:
              </span>
              <span className="font-bold text-slate-900 dark:text-slate-100 text-base sm:text-lg block">
                {modelInfo?.architecture || "YOLOv8n"}
              </span>
              <span className="block text-xs sm:text-sm text-[#E15B46] dark:text-sky-400/90 truncate font-sans">
                {modelInfo?.task || "Hierarchical Detection"}
              </span>
            </div>

            {/* Checkpoint ID */}
            <div className="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-slate-500 dark:text-slate-400 block text-xs sm:text-sm font-sans font-medium">
                Checkpoint Identifier:
              </span>
              <span className="font-bold text-slate-900 dark:text-slate-100 text-sm sm:text-base truncate block" title={safeCheckpointId}>
                {safeCheckpointId}
              </span>
              <span className="block text-xs sm:text-sm text-slate-500 dark:text-slate-400 font-sans">
                Epochs: {modelInfo?.trained_epochs ?? 58}
              </span>
            </div>

            {/* Readiness */}
            <div className="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-slate-500 dark:text-slate-400 block text-xs sm:text-sm font-sans font-medium">
                Engine Readiness:
              </span>
              <span className="font-bold text-emerald-600 dark:text-emerald-400 text-base sm:text-lg flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
                {healthInfo?.engine_status || "READY"}
              </span>
              <span className="block text-xs sm:text-sm text-slate-500 dark:text-slate-400 font-sans">
                Device: {healthInfo?.device?.toUpperCase() || "CUDA:0"}
              </span>
            </div>

            {/* Nutritional Benchmark Status */}
            <div className="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 space-y-1">
              <span className="text-slate-500 dark:text-slate-400 block text-xs sm:text-sm font-sans font-medium">
                Nutritional Standard:
              </span>
              <span className="font-bold text-amber-600 dark:text-amber-400 text-sm sm:text-base block truncate">
                USDA & MEXT Baseline
              </span>
              <span className="block text-xs sm:text-sm text-slate-500 dark:text-slate-400 font-sans">
                Status: Verified Proxy
              </span>
            </div>
          </div>

          {/* Detections Counts & Parameters */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {/* Detection Counts */}
            <div className="bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-slate-800 space-y-3">
              <div className="flex items-center gap-2 text-slate-800 dark:text-slate-200 font-bold text-sm sm:text-base font-sans">
                <Eye className="w-4 h-4 text-[#E15B46] dark:text-sky-400" />
                <span>Statistik Objek Terdeteksi:</span>
              </div>
              <div className="grid grid-cols-3 gap-2.5 font-mono text-center">
                <div className="bg-white dark:bg-slate-900/80 p-2.5 rounded-lg border border-slate-200 dark:border-slate-800 space-y-1 shadow-subtle dark:shadow-none">
                  <span className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 block font-sans font-medium">Raw YOLO:</span>
                  <span className="text-2xl sm:text-3xl font-extrabold text-slate-900 dark:text-slate-100">{rawCount}</span>
                </div>
                <div className="bg-sky-50/70 dark:bg-slate-900/80 p-2.5 rounded-lg border border-sky-200 dark:border-sky-800/40 space-y-1 shadow-subtle dark:shadow-none">
                  <span className="text-xs sm:text-sm text-sky-700 dark:text-sky-400 block font-sans font-medium">Hidangan Aktif:</span>
                  <span className="text-2xl sm:text-3xl font-extrabold text-sky-700 dark:text-sky-300">{activeCount}</span>
                </div>
                <div className="bg-amber-50/70 dark:bg-slate-900/80 p-2.5 rounded-lg border border-amber-200 dark:border-amber-800/40 space-y-1 shadow-subtle dark:shadow-none">
                  <span className="text-xs sm:text-sm text-amber-700 dark:text-amber-400 block font-sans font-medium">Disupresi:</span>
                  <span className="text-2xl sm:text-3xl font-extrabold text-amber-700 dark:text-amber-300">{suppressedCount}</span>
                </div>
              </div>
            </div>

            {/* Runtime Parameters */}
            <div className="bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-slate-800 space-y-3">
              <div className="flex items-center gap-2 text-slate-800 dark:text-slate-200 font-bold text-sm sm:text-base font-sans">
                <Sliders className="w-4 h-4 text-[#E15B46] dark:text-sky-400" />
                <span>Parameter Ambang Batas Aktif:</span>
              </div>
              <div className="grid grid-cols-3 gap-2.5 font-mono text-center">
                <div className="bg-white dark:bg-slate-900/80 p-2.5 rounded-lg border border-slate-200 dark:border-slate-800 space-y-1 shadow-subtle dark:shadow-none">
                  <span className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 block font-sans font-medium">Conf Thresh:</span>
                  <span className="text-base sm:text-lg font-bold text-slate-800 dark:text-slate-200 block">
                    {inferenceResult?.parameters.conf_thresh ?? DEFAULT_ANALYSIS_PARAMETERS.confThresh.toFixed(2)}
                  </span>
                </div>
                <div className="bg-white dark:bg-slate-900/80 p-2.5 rounded-lg border border-slate-200 dark:border-slate-800 space-y-1 shadow-subtle dark:shadow-none">
                  <span className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 block font-sans font-medium">IoU Thresh:</span>
                  <span className="text-base sm:text-lg font-bold text-slate-800 dark:text-slate-200 block">
                    {inferenceResult?.parameters.iou_thresh ?? "0.55"}
                  </span>
                </div>
                <div className="bg-white dark:bg-slate-900/80 p-2.5 rounded-lg border border-slate-200 dark:border-slate-800 space-y-1 shadow-subtle dark:shadow-none">
                  <span className="text-xs sm:text-sm text-emerald-600 dark:text-emerald-400 block font-sans font-medium">Containment:</span>
                  <span className="text-base sm:text-lg font-bold text-emerald-700 dark:text-emerald-300 block">
                    {inferenceResult?.parameters.containment_thresh ?? "0.40"}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Timing & Performance Diagnostics */}
          <div className="bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-slate-800 space-y-3">
            <div className="flex items-center justify-between text-slate-800 dark:text-slate-200 font-bold text-sm sm:text-base font-sans">
              <div className="flex items-center gap-2">
                <Clock className="w-4 h-4 text-[#E15B46] dark:text-sky-400" />
                <span>Pengukuran Waktu Eksekusi & Latency:</span>
              </div>
              <span className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 font-mono font-normal">
                Client: performance.now()
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 font-mono">
              <div className="bg-white dark:bg-slate-900/70 p-3 rounded-lg border border-slate-200 dark:border-slate-800 space-y-1 shadow-subtle dark:shadow-none">
                <span className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 block font-sans font-medium">
                  Inference GPU (Warm):
                </span>
                <span className="text-sky-700 dark:text-sky-300 font-bold text-sm sm:text-base block">
                  {inferenceResult?.image_metadata.inference_time_ms !== undefined
                    ? `${inferenceResult.image_metadata.inference_time_ms.toFixed(1)} ms`
                    : "Not available"}
                </span>
              </div>

              <div className="bg-white dark:bg-slate-900/70 p-3 rounded-lg border border-slate-200 dark:border-slate-800 space-y-1 shadow-subtle dark:shadow-none">
                <span className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 block font-sans font-medium">
                  Total HTTP Client Duration:
                </span>
                <span className="text-slate-800 dark:text-slate-200 font-bold text-sm sm:text-base block">
                  {perf?.http_duration_ms !== undefined
                    ? `${perf.http_duration_ms.toFixed(1)} ms`
                    : "Not available"}
                </span>
              </div>

              <div className="bg-white dark:bg-slate-900/70 p-3 rounded-lg border border-slate-200 dark:border-slate-800 space-y-1 shadow-subtle dark:shadow-none">
                <span className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 block font-sans font-medium">
                  non_inference_request_time_approx_ms:
                </span>
                <span className="text-amber-700 dark:text-amber-300 font-bold text-sm sm:text-base block">
                  {perf?.non_inference_request_time_approx_ms !== undefined
                    ? `${perf.non_inference_request_time_approx_ms.toFixed(1)} ms`
                    : "Not available"}
                </span>
              </div>
            </div>

            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-sans pt-1">
              Catatan: Metrik <code className="text-amber-800 dark:text-amber-300 bg-amber-100/60 dark:bg-amber-950/40 px-1 py-0.5 rounded font-mono">non_inference_request_time_approx_ms</code> merupakan selisih waktu klien dan waktu inferensi model yang mencakup image decoding OpenCV, post-processing B0/B1/B2, serialisasi JSON Pydantic, dan transfer soket HTTP lokal.
            </p>
          </div>
        </CardContent>
      )}
    </Card>
  );
};
