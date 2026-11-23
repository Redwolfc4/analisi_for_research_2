import React from "react";
import type { PlateSummaryCardProps } from "@/types";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { ProvenanceBadge } from "@/components/scientific/ProvenanceBadge";
import { MetricItem } from "@/components/common/MetricItem";
import { Flame, Scale, Utensils, AlertCircle } from "lucide-react";

export type { PlateSummaryCardProps };

export const PlateSummaryCard: React.FC<PlateSummaryCardProps> = ({
  summary,
  baselineMethod,
  latencyMs,
}) => {
  return (
    <Card className="border-slate-200 dark:border-sky-900/40">
      <CardHeader className="flex flex-row items-center justify-between py-3">
        <div className="flex items-center gap-2">
          <Utensils className="w-4 h-4 text-[#E15B46] dark:text-sky-400" />
          <CardTitle>Ringkasan Estimasi Piring (Plate Summary)</CardTitle>
        </div>
        <ProvenanceBadge status={summary.empirical_validation_status} />
      </CardHeader>

      <CardContent className="space-y-4">
        {/* Key Metrics Grid */}
        <div className="grid grid-cols-3 gap-3">
          <MetricItem
            icon={<Utensils className="w-3.5 h-3.5" />}
            label="Jumlah Potong"
            value={summary.total_pieces_detected}
            unit="pcs"
            subtext={`Status: ${summary.execution_status}`}
          />
          <MetricItem
            icon={<Scale className="w-3.5 h-3.5" />}
            label="Berat Referensi"
            value={summary.total_estimated_weight_g.toFixed(1)}
            unit="g"
            subtext="Fisik: null (Belum Diukur)"
            variant="warning"
          />
          <MetricItem
            icon={<Flame className="w-3.5 h-3.5" />}
            label="Total Energi"
            value={
              summary.total_estimated_kcal !== null
                ? summary.total_estimated_kcal.toFixed(2)
                : "null"
            }
            unit="kcal"
            subtext={`Metode: ${baselineMethod}`}
            variant="primary"
          />
        </div>

        {/* Assumptions & Integrity Notice */}
        {summary.has_unverified_assumptions && (
          <div className="flex items-center gap-2 p-2.5 rounded-xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-900/50 text-xs text-amber-800 dark:text-amber-300">
            <AlertCircle className="w-4 h-4 text-amber-600 dark:text-amber-400 shrink-0" />
            <span>Memiliki asumsi resep belum tervalidasi fisik (porsi proksi resep).</span>
          </div>
        )}

        {/* Execution Latency Notice */}
        {latencyMs !== undefined && (
          <div className="flex items-center justify-between text-[11px] text-slate-500 font-mono pt-1 border-t border-slate-100 dark:border-slate-800/80">
            <span>Inferensi YOLOv8n + Calorie Latency:</span>
            <span>{latencyMs.toFixed(1)} ms</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
};
