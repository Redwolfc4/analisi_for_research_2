import React from "react";
import type { MacroNutrientBarProps } from "@/types";

export type { MacroNutrientBarProps };

export const MacroNutrientBar: React.FC<MacroNutrientBarProps> = ({ macros }) => {
  const p = macros.protein_g ?? 0;
  const f = macros.fat_g ?? 0;
  const c = macros.carbohydrate_g ?? 0;
  const total = p + f + c;

  const pPct = total > 0 ? (p / total) * 100 : 0;
  const fPct = total > 0 ? (f / total) * 100 : 0;
  const cPct = total > 0 ? (c / total) * 100 : 0;

  return (
    <div className="space-y-2">
      <div className="flex justify-between items-center text-xs text-slate-500 dark:text-slate-400">
        <span className="font-medium text-slate-700 dark:text-slate-300">Estimasi Makronutrisi Piring:</span>
        <span className="font-mono">{total.toFixed(1)}g total</span>
      </div>

      {/* Stacked bar */}
      <div className="h-2 w-full bg-slate-200 dark:bg-slate-800 rounded-full overflow-hidden flex">
        <div
          style={{ width: `${pPct}%` }}
          className="bg-blue-500 h-full transition-all duration-300"
          title={`Protein: ${p.toFixed(1)}g (${pPct.toFixed(0)}%)`}
        />
        <div
          style={{ width: `${fPct}%` }}
          className="bg-amber-500 h-full transition-all duration-300"
          title={`Lemak: ${f.toFixed(1)}g (${fPct.toFixed(0)}%)`}
        />
        <div
          style={{ width: `${cPct}%` }}
          className="bg-emerald-500 h-full transition-all duration-300"
          title={`Karbohidrat: ${c.toFixed(1)}g (${cPct.toFixed(0)}%)`}
        />
      </div>

      {/* Legend & values */}
      <div className="grid grid-cols-3 gap-2 pt-1 text-center font-mono text-xs">
        <div className="bg-slate-50 dark:bg-slate-950/60 p-1.5 rounded-lg border border-slate-200 dark:border-slate-800 shadow-subtle dark:shadow-none">
          <div className="flex items-center justify-center gap-1.5 text-blue-600 dark:text-blue-400 font-sans text-[11px]">
            <span className="w-2 h-2 rounded-full bg-blue-500" />
            Protein
          </div>
          <div className="text-slate-900 dark:text-slate-200 font-semibold mt-0.5">
            {macros.protein_g !== null ? `${macros.protein_g.toFixed(1)}g` : "null"}
          </div>
        </div>

        <div className="bg-slate-50 dark:bg-slate-950/60 p-1.5 rounded-lg border border-slate-200 dark:border-slate-800 shadow-subtle dark:shadow-none">
          <div className="flex items-center justify-center gap-1.5 text-amber-600 dark:text-amber-400 font-sans text-[11px]">
            <span className="w-2 h-2 rounded-full bg-amber-500" />
            Lemak
          </div>
          <div className="text-slate-900 dark:text-slate-200 font-semibold mt-0.5">
            {macros.fat_g !== null ? `${macros.fat_g.toFixed(1)}g` : "null"}
          </div>
        </div>

        <div className="bg-slate-50 dark:bg-slate-950/60 p-1.5 rounded-lg border border-slate-200 dark:border-slate-800 shadow-subtle dark:shadow-none">
          <div className="flex items-center justify-center gap-1.5 text-emerald-600 dark:text-emerald-400 font-sans text-[11px]">
            <span className="w-2 h-2 rounded-full bg-emerald-500" />
            Karbo
          </div>
          <div className="text-slate-900 dark:text-slate-200 font-semibold mt-0.5">
            {macros.carbohydrate_g !== null
              ? `${macros.carbohydrate_g.toFixed(1)}g`
              : "null"}
          </div>
        </div>
      </div>
    </div>
  );
};

