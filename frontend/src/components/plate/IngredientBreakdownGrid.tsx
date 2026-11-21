import React from "react";
import { IngredientBreakdownGridProps } from "@/types";

export type { IngredientBreakdownGridProps };

export const IngredientBreakdownGrid: React.FC<IngredientBreakdownGridProps> = ({
  components,
  className = "",
}) => {
  return (
    <div className={`mt-2.5 pl-4 border-l-2 border-slate-200 dark:border-slate-800 space-y-1 text-xs ${className}`}>
      <div className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">
        Komposisi Bahan (Formula B2):
      </div>
      <div className="grid grid-cols-2 gap-1.5 font-mono text-[11px] text-slate-600 dark:text-slate-400">
        <div className="bg-slate-50 dark:bg-slate-950/50 p-1.5 rounded border border-slate-200/60 dark:border-slate-800/60">
          <span className="text-slate-800 dark:text-slate-200 font-medium">Topping ({components.topping_name}):</span>{" "}
          {components.topping_weight_g.toFixed(1)}g ({components.topping_kcal.toFixed(1)} kcal)
        </div>
        <div className="bg-slate-50 dark:bg-slate-950/50 p-1.5 rounded border border-slate-200/60 dark:border-slate-800/60">
          <span className="text-slate-800 dark:text-slate-200 font-medium">Shari:</span>{" "}
          {components.shari_weight_g.toFixed(1)}g ({components.shari_kcal.toFixed(1)} kcal)
        </div>
        {components.nori_weight_g > 0 && (
          <div className="bg-slate-50 dark:bg-slate-950/50 p-1.5 rounded border border-slate-200/60 dark:border-slate-800/60">
            <span className="text-slate-800 dark:text-slate-200 font-medium">Nori:</span>{" "}
            {components.nori_weight_g.toFixed(1)}g ({components.nori_kcal.toFixed(1)} kcal)
          </div>
        )}
        {components.sauce_weight_g > 0 && (
          <div className="bg-slate-50 dark:bg-slate-950/50 p-1.5 rounded border border-slate-200/60 dark:border-slate-800/60">
            <span className="text-slate-800 dark:text-slate-200 font-medium">Sauce/Mayo:</span>{" "}
            {components.sauce_weight_g.toFixed(1)}g ({components.sauce_kcal.toFixed(1)} kcal)
          </div>
        )}
      </div>
    </div>
  );
};
