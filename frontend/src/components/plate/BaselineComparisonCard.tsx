import React from "react";
import { BaselineComparisonCardProps } from "@/types";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { BarChart3, Info } from "lucide-react";

export type { BaselineComparisonCardProps };

export const BaselineComparisonCard: React.FC<BaselineComparisonCardProps> = ({
  comparison,
}) => {
  return (
    <Card className="border-slate-200 dark:border-slate-800">
      <CardHeader className="py-3 flex flex-row items-center justify-between">
        <div className="flex items-center gap-2">
          <BarChart3 className="w-4 h-4 text-[#E15B46] dark:text-sky-400" />
          <CardTitle>Energy estimates (B1 and B2)</CardTitle>
        </div>
        <span className="text-xs font-mono text-slate-500">Same recipe, two forms</span>
      </CardHeader>

      <CardContent className="space-y-3">
        <div className="grid grid-cols-2 gap-2.5">
          {/* Baseline B1 */}
          <div className="bg-slate-50 dark:bg-slate-950 p-3 rounded-xl border border-slate-200 dark:border-slate-800">
            <div className="text-xs font-semibold text-slate-800 dark:text-slate-200">Baseline B1</div>
            <div className="text-[10px] text-slate-500 mt-0.5">Energy density × weight</div>
            <div className="text-sm font-bold font-mono text-sky-700 dark:text-sky-400 mt-2">
              {comparison.b1_composite_total_kcal !== null
                ? `${comparison.b1_composite_total_kcal.toFixed(2)} kcal`
                : "null"}
            </div>
            <div
              className="text-[10px] text-amber-700 dark:text-amber-400 mt-1 font-mono truncate font-medium"
              title={comparison.b1_status}
            >
              Status: {comparison.b1_status}
            </div>
          </div>

          {/* Baseline B2 */}
          <div className="bg-sky-50 dark:bg-slate-950 p-3 rounded-xl border border-sky-200 dark:border-sky-800/60 dark:bg-sky-950/20">
            <div className="text-xs font-semibold text-sky-800 dark:text-sky-300">Baseline B2 (default)</div>
            <div className="text-[10px] text-sky-600 dark:text-slate-400 mt-0.5">Sum of the recipe components</div>
            <div className="text-sm font-bold font-mono text-sky-700 dark:text-sky-300 mt-2">
              {comparison.b2_deconstructed_total_kcal !== null
                ? `${comparison.b2_deconstructed_total_kcal.toFixed(2)} kcal`
                : "null"}
            </div>
            <div className="text-[10px] text-emerald-700 dark:text-emerald-400 mt-1 font-mono font-medium">
              Status: {comparison.b2_status}
            </div>
          </div>
        </div>

        <div className="flex items-start gap-2 bg-slate-50 dark:bg-slate-950/60 p-2.5 rounded-xl border border-slate-200 dark:border-slate-800/80 text-[11px] text-slate-600 dark:text-slate-400">
          <Info className="w-3.5 h-3.5 text-sky-600 dark:text-sky-400 shrink-0 mt-0.5" />
          <p>
            B1 is derived from B2. It uses the same recipe values as an energy density, so the
            two results agree by construction and do not validate each other.
          </p>
        </div>
      </CardContent>
    </Card>
  );
};
