import React, { useState } from "react";
import {
  InferenceAnalyzeResponse,
  HealthResponse,
  ModelInfoResponse,
} from "@/types/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import {
  Cpu,
  ChevronDown,
  ChevronUp,
  Clock,
  Sliders,
  Database,
  Eye,
} from "lucide-react";

interface ScientificDiagnosticsPanelProps {
  inferenceResult: InferenceAnalyzeResponse | null;
  healthInfo: HealthResponse | null;
  modelInfo?: ModelInfoResponse | null;
}

export const ScientificDiagnosticsPanel: React.FC<
  ScientificDiagnosticsPanelProps
> = ({ inferenceResult, healthInfo, modelInfo }) => {
  const [isOpen, setIsOpen] = useState(true);

  // Safe model checkpoint identifier (never expose absolute filesystem paths)
  const safeCheckpointId = inferenceResult?.parameters.model_checkpoint
    ? inferenceResult.parameters.model_checkpoint.split("/").slice(-2).join("/")
    : modelInfo?.checkpoint_path
    ? modelInfo.checkpoint_path.split("/").slice(-2).join("/")
    : "E2_stage2_private11/best.pt";

  const rawCount = inferenceResult?.detections.length ?? 0;
  const activeCount = inferenceResult?.summary.total_pieces_detected ?? 0;
  const suppressedCount = rawCount - activeCount;

  const perf = inferenceResult?.client_performance;

  return (
    <Card className="border-slate-800 bg-slate-900/90 shadow-sm">
      <CardHeader className="py-3 flex flex-row items-center justify-between cursor-pointer" onClick={() => setIsOpen(!isOpen)}>
        <div className="flex items-center gap-2">
          <Cpu className="w-4 h-4 text-sky-400" />
          <CardTitle>Scientific Diagnostics & Inference Provenance</CardTitle>
          <Badge variant="outline" size="sm">
            JOUTICA Audit
          </Badge>
        </div>
        <button
          type="button"
          aria-expanded={isOpen}
          aria-label="Toggle Scientific Diagnostics Panel"
          className="text-slate-400 hover:text-slate-200 transition-colors p-1"
        >
          {isOpen ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </button>
      </CardHeader>

      {isOpen && (
        <CardContent className="space-y-4 pt-1">
          {/* Metadata Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs font-mono">
            {/* Architecture */}
            <div className="bg-slate-950 p-2.5 rounded border border-slate-800">
              <span className="text-slate-500 block text-[10px] font-sans">
                Model Architecture:
              </span>
              <span className="font-semibold text-slate-200">
                {modelInfo?.architecture || "YOLOv8n"}
              </span>
              <span className="block text-[10px] text-sky-400/90 truncate">
                {modelInfo?.task || "Hierarchical Detection"}
              </span>
            </div>

            {/* Checkpoint ID */}
            <div className="bg-slate-950 p-2.5 rounded border border-slate-800">
              <span className="text-slate-500 block text-[10px] font-sans">
                Checkpoint Identifier:
              </span>
              <span className="font-semibold text-slate-200 truncate block" title={safeCheckpointId}>
                {safeCheckpointId}
              </span>
              <span className="block text-[10px] text-slate-400">
                Epochs: {modelInfo?.trained_epochs ?? 58}
              </span>
            </div>

            {/* Readiness */}
            <div className="bg-slate-950 p-2.5 rounded border border-slate-800">
              <span className="text-slate-500 block text-[10px] font-sans">
                Engine Readiness:
              </span>
              <span className="font-semibold text-emerald-400 flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                {healthInfo?.engine_status || "READY"}
              </span>
              <span className="block text-[10px] text-slate-400">
                Device: {healthInfo?.device?.toUpperCase() || "CUDA:0"}
              </span>
            </div>

            {/* Empirical Status */}
            <div className="bg-slate-950 p-2.5 rounded border border-slate-800">
              <span className="text-slate-500 block text-[10px] font-sans">
                Empirical Validation:
              </span>
              <span className="font-semibold text-amber-400 text-[11px] block truncate">
                {inferenceResult?.summary.empirical_validation_status ||
                  "RECIPE_DERIVED_PROXY"}
              </span>
              <span className="block text-[10px] text-slate-400">
                Ground Truth: null
              </span>
            </div>
          </div>

          {/* Detections Counts & Parameters */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
            {/* Detection Counts */}
            <div className="bg-slate-950 p-3 rounded border border-slate-800 space-y-2">
              <div className="flex items-center gap-1.5 text-slate-300 font-semibold font-sans">
                <Eye className="w-3.5 h-3.5 text-sky-400" />
                <span>Statistik Objek Terdeteksi:</span>
              </div>
              <div className="grid grid-cols-3 gap-2 font-mono text-center">
                <div className="bg-slate-900/80 p-2 rounded border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Raw YOLO:</span>
                  <span className="text-base font-bold text-slate-100">{rawCount}</span>
                </div>
                <div className="bg-slate-900/80 p-2 rounded border border-sky-800/40">
                  <span className="text-[10px] text-sky-400 block font-sans">Hidangan Aktif:</span>
                  <span className="text-base font-bold text-sky-300">{activeCount}</span>
                </div>
                <div className="bg-slate-900/80 p-2 rounded border border-amber-800/40">
                  <span className="text-[10px] text-amber-400 block font-sans">Disupresi:</span>
                  <span className="text-base font-bold text-amber-300">{suppressedCount}</span>
                </div>
              </div>
            </div>

            {/* Runtime Parameters */}
            <div className="bg-slate-950 p-3 rounded border border-slate-800 space-y-2">
              <div className="flex items-center gap-1.5 text-slate-300 font-semibold font-sans">
                <Sliders className="w-3.5 h-3.5 text-sky-400" />
                <span>Parameter Ambang Batas Aktif:</span>
              </div>
              <div className="grid grid-cols-3 gap-2 font-mono text-center text-xs">
                <div className="bg-slate-900/80 p-2 rounded border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">Conf Thresh:</span>
                  <span className="text-slate-200">
                    {inferenceResult?.parameters.conf_thresh ?? "0.25"}
                  </span>
                </div>
                <div className="bg-slate-900/80 p-2 rounded border border-slate-800">
                  <span className="text-[10px] text-slate-400 block font-sans">IoU Thresh:</span>
                  <span className="text-slate-200">
                    {inferenceResult?.parameters.iou_thresh ?? "0.45"}
                  </span>
                </div>
                <div className="bg-slate-900/80 p-2 rounded border border-slate-800">
                  <span className="text-[10px] text-emerald-400 block font-sans">Containment:</span>
                  <span className="text-emerald-300">
                    {inferenceResult?.parameters.containment_thresh ?? "0.40"}
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Timing & Performance Diagnostics */}
          <div className="bg-slate-950 p-3 rounded border border-slate-800 space-y-2 text-xs">
            <div className="flex items-center justify-between text-slate-300 font-semibold font-sans">
              <div className="flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5 text-sky-400" />
                <span>Pengukuran Waktu Eksekusi & Latency:</span>
              </div>
              <span className="text-[10px] text-slate-500 font-mono">
                Client: performance.now()
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 font-mono text-xs">
              <div className="bg-slate-900/70 p-2 rounded border border-slate-800">
                <span className="text-[10px] text-slate-400 block font-sans">
                  Inference GPU (Warm):
                </span>
                <span className="text-sky-300 font-bold">
                  {inferenceResult?.image_metadata.inference_time_ms !== undefined
                    ? `${inferenceResult.image_metadata.inference_time_ms.toFixed(1)} ms`
                    : "Not available"}
                </span>
              </div>

              <div className="bg-slate-900/70 p-2 rounded border border-slate-800">
                <span className="text-[10px] text-slate-400 block font-sans">
                  Total HTTP Client Duration:
                </span>
                <span className="text-slate-200 font-bold">
                  {perf?.http_duration_ms !== undefined
                    ? `${perf.http_duration_ms.toFixed(1)} ms`
                    : "Not available"}
                </span>
              </div>

              <div className="bg-slate-900/70 p-2 rounded border border-slate-800">
                <span className="text-[10px] text-slate-400 block font-sans">
                  non_inference_request_time_approx_ms:
                </span>
                <span className="text-amber-300/90 font-bold">
                  {perf?.non_inference_request_time_approx_ms !== undefined
                    ? `${perf.non_inference_request_time_approx_ms.toFixed(1)} ms`
                    : "Not available"}
                </span>
              </div>
            </div>

            <p className="text-[10px] text-slate-500 leading-relaxed font-sans pt-1">
              Catatan: Metrik <code className="text-amber-300">non_inference_request_time_approx_ms</code> merupakan selisih waktu klien dan waktu inferensi model yang mencakup image decoding OpenCV, post-processing B0/B1/B2, serialisasi JSON Pydantic, dan transfer soket HTTP lokal.
            </p>
          </div>

          {/* Scientific Provenance Notice */}
          <div className="flex items-start gap-2.5 p-2.5 rounded bg-amber-950/20 border border-amber-900/40 text-[11px] text-amber-200/90 leading-relaxed">
            <Database className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
            <div>
              <strong>Provenans Nutrisi & Bobot:</strong> Nilai kalori diturunkan secara deterministik dari tabel gizi resmi USDA FoodData Central & MEXT Japan Standard Tables of Food Composition. Estimasi gramasi berstatus proksi asumsi resep (<code className="text-amber-300 font-mono">UNVERIFIED_PORTION_ASSUMPTION</code>).
            </div>
          </div>
        </CardContent>
      )}
    </Card>
  );
};
