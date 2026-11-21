import React from "react";
import { BaselineComparisonResponse } from "@/types/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { BarChart3, Info } from "lucide-react";

interface BaselineComparisonCardProps {
  comparison: BaselineComparisonResponse;
}

export const BaselineComparisonCard: React.FC<BaselineComparisonCardProps> = ({
  comparison,
}) => {
  return (
    <Card>
      <CardHeader className="py-3 flex flex-row items-center justify-between">
        <div className="flex items-center gap-2">
          <BarChart3 className="w-4 h-4 text-sky-400" />
          <CardTitle>Perbandingan Antar-Metode Baseline (B0 / B1 / B2)</CardTitle>
        </div>
        <span className="text-xs font-mono text-slate-500">Formula Komparasi Gizi</span>
      </CardHeader>

      <CardContent className="space-y-3">
        <div className="grid grid-cols-3 gap-2.5">
          {/* Baseline B0 */}
          <div className="bg-slate-950 p-2.5 rounded border border-slate-800">
            <div className="text-xs font-semibold text-slate-300">Baseline B0</div>
            <div className="text-[10px] text-slate-500 mt-0.5">Survei Utuh (Whole Dish)</div>
            <div className="text-sm font-bold font-mono text-sky-400 mt-2">
              {comparison.b0_direct_total_kcal !== null
                ? `${comparison.b0_direct_total_kcal.toFixed(2)} kcal`
                : "null"}
            </div>
            <div className="text-[10px] text-slate-500 mt-1 font-mono">
              Cakupan: {comparison.b0_coverage_pieces} ({comparison.b0_status})
            </div>
          </div>

          {/* Baseline B1 */}
          <div className="bg-slate-950 p-2.5 rounded border border-slate-800">
            <div className="text-xs font-semibold text-slate-300">Baseline B1</div>
            <div className="text-[10px] text-slate-500 mt-0.5">Densitas Energi Hidangan</div>
            <div className="text-sm font-bold font-mono text-sky-400 mt-2">
              {comparison.b1_composite_total_kcal !== null
                ? `${comparison.b1_composite_total_kcal.toFixed(2)} kcal`
                : "null"}
            </div>
            <div
              className="text-[10px] text-amber-400 mt-1 font-mono truncate"
              title={comparison.b1_status}
            >
              Relasi: {comparison.b1_status}
            </div>
          </div>

          {/* Baseline B2 */}
          <div className="bg-slate-950 p-2.5 rounded border border-sky-800/60 bg-sky-950/20">
            <div className="text-xs font-semibold text-sky-300">Baseline B2 (Utama)</div>
            <div className="text-[10px] text-slate-400 mt-0.5">Komposisi Resep (Sum of Parts)</div>
            <div className="text-sm font-bold font-mono text-sky-300 mt-2">
              {comparison.b2_deconstructed_total_kcal !== null
                ? `${comparison.b2_deconstructed_total_kcal.toFixed(2)} kcal`
                : "null"}
            </div>
            <div className="text-[10px] text-emerald-400 mt-1 font-mono">
              Status: {comparison.b2_status}
            </div>
          </div>
        </div>

        <div className="flex items-start gap-2 bg-slate-950/60 p-2 rounded border border-slate-800/80 text-[11px] text-slate-400">
          <Info className="w-3.5 h-3.5 text-sky-400 shrink-0 mt-0.5" />
          <p>
            B1 memiliki relasi matematis <code className="text-amber-300 font-mono">DERIVED_FROM_B2</code> karena ketiadaan tabel densitas energi terpisah pada sebagian kelas sushi di basis data survei.
          </p>
        </div>
      </CardContent>
    </Card>
  );
};
