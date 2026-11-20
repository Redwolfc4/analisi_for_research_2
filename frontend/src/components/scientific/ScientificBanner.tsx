import React from "react";
import { ShieldAlert } from "lucide-react";

export const ScientificBanner: React.FC = () => {
  return (
    <div className="bg-amber-50/80 dark:bg-amber-950/20 border-l-4 border-amber-500 p-4 rounded-xl border border-amber-200/80 dark:border-amber-900/40 text-xs text-slate-700 dark:text-slate-300 shadow-subtle dark:shadow-none transition-colors">
      <div className="flex items-start gap-3">
        <ShieldAlert className="w-5 h-5 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <div className="font-semibold text-amber-900 dark:text-amber-300 flex items-center gap-2">
            <span>PERINGATAN METODOLOGI ILMIAH (STATUS: RECIPE_DERIVED_PROXY)</span>
          </div>
          <p className="leading-relaxed text-slate-600 dark:text-slate-400">
            Estimasi berat dan kalori menggunakan referensi komposisi makanan
            terverifikasi (USDA FDC / MEXT Japan),{" "}
            <strong className="text-slate-800 dark:text-slate-200">
              belum divalidasi dengan pengukuran fisik sampel ini
            </strong>
            . Nilai bobot fisik aktual bertanda{" "}
            <code className="text-amber-800 dark:text-amber-300 bg-amber-100 dark:bg-slate-950 px-1.5 py-0.5 rounded font-mono font-medium">
              null
            </code>{" "}
            karena belum melalui regresi porsi berbasis ground truth empiris.
          </p>
        </div>
      </div>
    </div>
  );
};
