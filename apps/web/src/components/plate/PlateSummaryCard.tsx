import React from "react";
import { PlateSummaryResponse, BaselineMethod } from "@/types/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { ProvenanceBadge } from "@/components/scientific/ProvenanceBadge";
import { Flame, Scale, Utensils, AlertCircle } from "lucide-react";

interface PlateSummaryCardProps {
  summary: PlateSummaryResponse;
  baselineMethod: BaselineMethod;
  latencyMs?: number;
}

export const PlateSummaryCard: React.FC<PlateSummaryCardProps> = ({
  summary,
  baselineMethod,
  latencyMs,
}) => {
  return (
    <Card className="border-sky-900/40">
      <CardHeader className="flex flex-row items-center justify-between py-3">
        <div className="flex items-center gap-2">
          <Utensils className="w-4 h-4 text-sky-400" />
          <CardTitle>Ringkasan Estimasi Piring (Plate Summary)</CardTitle>
        </div>
        <ProvenanceBadge status={summary.empirical_validation_status} />
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Key Metrics Grid */}
        <div className="grid grid-cols-3 gap-3">
          {/* Total Pieces */}
          <div className="bg-slate-950 p-3 rounded border border-slate-800">
            <div className="flex items-center gap-1.5 text-xs text-slate-400">
              <Utensils className="w-3.5 h-3.5 text-sky-400" />
              <span>Jumlah Potong</span>
            </div>
            <div className="text-xl font-bold font-mono text-slate-100 mt-1">
              {summary.total_pieces_detected}
              <span className="text-xs font-normal text-slate-500 ml-1">pcs</span>
            </div>
            <div className="text-[10px] text-slate-500 mt-0.5">
              Status: {summary.execution_status}
            </div>
          </div>

          {/* Reference Weight */}
          <div className="bg-slate-950 p-3 rounded border border-slate-800">
            <div className="flex items-center gap-1.5 text-xs text-slate-400">
              <Scale className="w-3.5 h-3.5 text-amber-400" />
              <span>Berat Referensi</span>
            </div>
            <div className="text-xl font-bold font-mono text-slate-100 mt-1">
              {summary.total_estimated_weight_g.toFixed(1)}
              <span className="text-xs font-normal text-slate-500 ml-1">g</span>
            </div>
            <div className="text-[10px] text-amber-400/90 font-mono mt-0.5" title="Belum diukur ground truth">
              Fisik: null (Belum Diukur)
            </div>
          </div>

          {/* Estimated Calories */}
          <div className="bg-slate-950 p-3 rounded border border-sky-800/50 bg-sky-950/20">
            <div className="flex items-center gap-1.5 text-xs text-sky-400">
              <Flame className="w-3.5 h-3.5 text-sky-400" />
              <span>Total Energi</span>
            </div>
            <div className="text-xl font-bold font-mono text-sky-300 mt-1">
              {summary.total_estimated_kcal !== null
                ? summary.total_estimated_kcal.toFixed(2)
                : "null"}
              <span className="text-xs font-normal text-sky-400/80 ml-1">kcal</span>
            </div>
            <div className="text-[10px] text-sky-400/70 font-mono mt-0.5">
              Metode: {baselineMethod}
            </div>
          </div>
        </div>

        {/* Assumptions & Integrity Notice */}
        {summary.has_unverified_assumptions && (
          <div className="flex items-center gap-2 p-2 rounded bg-amber-950/30 border border-amber-900/50 text-xs text-amber-300">
            <AlertCircle className="w-4 h-4 text-amber-400 shrink-0" />
            <span>Memiliki asumsi resep belum tervalidasi fisik (porsi proksi resep).</span>
          </div>
        )}

        {/* Execution Latency Notice */}
        {latencyMs !== undefined && (
          <div className="flex items-center justify-between text-[11px] text-slate-500 font-mono pt-1 border-t border-slate-800/80">
            <span>Inferensi YOLOv8n + Calorie Latency:</span>
            <span>{latencyMs.toFixed(1)} ms</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
};
