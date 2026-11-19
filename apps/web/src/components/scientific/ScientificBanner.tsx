import React from "react";
import { ShieldAlert } from "lucide-react";

export const ScientificBanner: React.FC = () => {
  return (
    <div className="bg-slate-900 border-l-4 border-amber-500 p-4 rounded-r-md border border-slate-800 text-xs text-slate-300 shadow-sm">
      <div className="flex items-start gap-3">
        <ShieldAlert className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <div className="font-semibold text-amber-300 flex items-center gap-2">
            <span>PERINGATAN METODOLOGI ILMIAH (STATUS: RECIPE_DERIVED_PROXY)</span>
          </div>
          <p className="leading-relaxed text-slate-400">
            Estimasi berat dan kalori menggunakan referensi komposisi makanan
            terverifikasi (USDA FDC / MEXT Japan),{" "}
            <strong className="text-slate-200">
              belum divalidasi dengan pengukuran fisik sampel ini
            </strong>
            . Nilai bobot fisik aktual bertanda{" "}
            <code className="text-amber-300 bg-slate-950 px-1 py-0.5 rounded font-mono">
              null
            </code>{" "}
            karena belum melalui regresi porsi berbasis ground truth empiris.
          </p>
        </div>
      </div>
    </div>
  );
};
