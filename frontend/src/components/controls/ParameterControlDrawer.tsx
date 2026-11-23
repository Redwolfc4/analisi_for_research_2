"use client";

import React from "react";
import { Sliders } from "lucide-react";
import { BaselineMethod, type ParameterControlDrawerProps } from "@/types";
import { PARAMETER_BOUNDS } from "@/constants/parameters";

export type { ParameterControlDrawerProps };

export const ParameterControlDrawer: React.FC<ParameterControlDrawerProps> = ({
  parameters,
  onChange,
  disabled = false,
}) => {
  return (
    <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl p-4 space-y-4 shadow-subtle dark:shadow-none">
      <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-2">
        <div className="flex items-center gap-2">
          <Sliders className="w-4 h-4 text-[#E15B46] dark:text-sky-400" />
          <h4 className="text-xs font-semibold text-slate-800 dark:text-slate-200 tracking-wide uppercase">
            Parameter Inferensi & Ambang Batas
          </h4>
        </div>
        <span className="text-[11px] font-mono text-slate-400">FastAPI Pipeline</span>
      </div>

      <div className="space-y-3">
        {/* Baseline Method Selection */}
        <div>
          <div className="flex justify-between items-center text-xs mb-1.5">
            <label className="font-medium text-slate-700 dark:text-slate-300">Metode Baseline Kalori:</label>
            <span className="font-mono text-[#E15B46] dark:text-sky-400 font-semibold">
              {parameters.baselineMethod}
            </span>
          </div>
          <div className="grid grid-cols-3 gap-2">
            {(["B0", "B1", "B2"] as BaselineMethod[]).map((method) => (
              <button
                key={method}
                type="button"
                onClick={() => onChange({ baselineMethod: method })}
                disabled={disabled}
                className={`py-1.5 text-xs font-mono font-medium rounded-xl border transition-colors ${
                  parameters.baselineMethod === method
                    ? "bg-[#FFF1EE] dark:bg-sky-600/30 border-[#E15B46] dark:border-sky-500 text-[#E15B46] dark:text-sky-300 shadow-sm"
                    : "bg-slate-50 dark:bg-slate-950/40 border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200 hover:border-slate-300 dark:hover:border-slate-700"
                } ${disabled ? "opacity-50 cursor-not-allowed" : ""}`}
              >
                {method}
              </button>
            ))}
          </div>
          <p className="text-[10px] text-slate-500 mt-1">
            {parameters.baselineMethod === "B0" && "B0: Kalori langsung per potong (survei hidangan utuh)."}
            {parameters.baselineMethod === "B1" && "B1: Densitas energi hidangan × berat porsi referensi."}
            {parameters.baselineMethod === "B2" && "B2: Penjumlahan komponen resep (topping + nasi + nori)."}
          </p>
        </div>

        {/* Confidence Threshold */}
        <div>
          <div className="flex justify-between items-center text-xs mb-1">
            <span className="text-slate-700 dark:text-slate-300">Confidence Threshold:</span>
            <span className="font-mono text-[#E15B46] dark:text-sky-400">
              {parameters.confThresh.toFixed(2)}
            </span>
          </div>
          <input
            type="range"
            min={PARAMETER_BOUNDS.confThresh.min}
            max={PARAMETER_BOUNDS.confThresh.max}
            step={PARAMETER_BOUNDS.confThresh.step}
            value={parameters.confThresh}
            onChange={(e) =>
              onChange({ confThresh: parseFloat(e.target.value) })
            }
            disabled={disabled}
            className="w-full h-1.5 bg-slate-200 dark:bg-slate-800 rounded-lg appearance-none cursor-pointer accent-[#E15B46] disabled:opacity-50"
          />
        </div>

        {/* IoU NMS Threshold */}
        <div>
          <div className="flex justify-between items-center text-xs mb-1">
            <span className="text-slate-700 dark:text-slate-300">IoU NMS Threshold:</span>
            <span className="font-mono text-sky-600 dark:text-sky-400">
              {parameters.iouThresh.toFixed(2)}
            </span>
          </div>
          <input
            type="range"
            min={PARAMETER_BOUNDS.iouThresh.min}
            max={PARAMETER_BOUNDS.iouThresh.max}
            step={PARAMETER_BOUNDS.iouThresh.step}
            value={parameters.iouThresh}
            onChange={(e) =>
              onChange({ iouThresh: parseFloat(e.target.value) })
            }
            disabled={disabled}
            className="w-full h-1.5 bg-slate-200 dark:bg-slate-800 rounded-lg appearance-none cursor-pointer accent-sky-500 disabled:opacity-50"
          />
        </div>

        {/* Containment Threshold */}
        <div>
          <div className="flex justify-between items-center text-xs mb-1">
            <span className="text-slate-700 dark:text-slate-300">Gunkan Containment Threshold:</span>
            <span className="font-mono text-emerald-600 dark:text-emerald-400">
              {parameters.containmentThresh.toFixed(2)}
            </span>
          </div>
          <input
            type="range"
            min={PARAMETER_BOUNDS.containmentThresh.min}
            max={PARAMETER_BOUNDS.containmentThresh.max}
            step={PARAMETER_BOUNDS.containmentThresh.step}
            value={parameters.containmentThresh}
            onChange={(e) =>
              onChange({ containmentThresh: parseFloat(e.target.value) })
            }
            disabled={disabled}
            className="w-full h-1.5 bg-slate-200 dark:bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-500 disabled:opacity-50"
          />
          <p className="text-[10px] text-slate-500 mt-0.5">
            Ambang batas heuristik penyerapan gunkan_nori ke dalam hidangan gunkan.
          </p>
        </div>
      </div>
    </div>
  );
};
