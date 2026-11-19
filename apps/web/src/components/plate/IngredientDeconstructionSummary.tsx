import React from "react";
import { DishDetectionItem } from "@/types/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { Layers, Info } from "lucide-react";

interface IngredientDeconstructionSummaryProps {
  detections: DishDetectionItem[];
}

export const IngredientDeconstructionSummary: React.FC<
  IngredientDeconstructionSummaryProps
> = ({ detections }) => {
  // Aggregate component breakdown strictly from active (non-excluded) items
  const summary = React.useMemo(() => {
    let shariWeight = 0;
    let shariKcal = 0;
    let toppingWeight = 0;
    let toppingKcal = 0;
    let noriWeight = 0;
    let noriKcal = 0;
    let sauceWeight = 0;
    let sauceKcal = 0;
    let activePiecesWithBreakdown = 0;

    for (const det of detections) {
      if (det.excluded_from_total || !det.components_breakdown) {
        continue;
      }

      const comp = det.components_breakdown;
      shariWeight += comp.shari_weight_g ?? 0;
      shariKcal += comp.shari_kcal ?? 0;
      toppingWeight += comp.topping_weight_g ?? 0;
      toppingKcal += comp.topping_kcal ?? 0;
      noriWeight += comp.nori_weight_g ?? 0;
      noriKcal += comp.nori_kcal ?? 0;
      sauceWeight += comp.sauce_weight_g ?? 0;
      sauceKcal += comp.sauce_kcal ?? 0;
      activePiecesWithBreakdown += 1;
    }

    const totalWeight = shariWeight + toppingWeight + noriWeight + sauceWeight;
    const totalKcal = shariKcal + toppingKcal + noriKcal + sauceKcal;

    return {
      shariWeight,
      shariKcal,
      toppingWeight,
      toppingKcal,
      noriWeight,
      noriKcal,
      sauceWeight,
      sauceKcal,
      totalWeight,
      totalKcal,
      activePiecesWithBreakdown,
    };
  }, [detections]);

  const hasData = summary.activePiecesWithBreakdown > 0;

  return (
    <Card className="border-slate-800">
      <CardHeader className="py-3 flex flex-row items-center justify-between">
        <div className="flex items-center gap-2">
          <Layers className="w-4 h-4 text-sky-400" />
          <CardTitle>Ringkasan Dekonstruksi Bahan Piring (Formula B2)</CardTitle>
        </div>
        <span className="text-xs font-mono text-slate-500">
          {summary.activePiecesWithBreakdown} Hidangan Terdekonstruksi
        </span>
      </CardHeader>

      <CardContent className="space-y-4">
        {!hasData ? (
          <div className="text-xs text-slate-500 text-center py-4">
            Tidak ada dekonstruksi bahan yang tersedia pada hidangan aktif.
          </div>
        ) : (
          <>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 text-xs font-mono">
              {/* Shari */}
              <div className="bg-slate-950 p-3 rounded border border-slate-800 space-y-1">
                <span className="text-[11px] font-sans text-slate-400 block font-semibold">
                  Shari (Nasi Sushi)
                </span>
                <div className="text-sm font-bold text-slate-100">
                  {summary.shariWeight.toFixed(1)}g
                </div>
                <div className="text-sky-300 font-bold text-xs">
                  {summary.shariKcal.toFixed(1)} kcal
                </div>
                <span className="text-[10px] text-slate-500 block font-sans">
                  Ref: FDC 1101800
                </span>
              </div>

              {/* Topping */}
              <div className="bg-slate-950 p-3 rounded border border-slate-800 space-y-1">
                <span className="text-[11px] font-sans text-slate-400 block font-semibold">
                  Topping (Ikan/Lauk)
                </span>
                <div className="text-sm font-bold text-slate-100">
                  {summary.toppingWeight.toFixed(1)}g
                </div>
                <div className="text-sky-300 font-bold text-xs">
                  {summary.toppingKcal.toFixed(1)} kcal
                </div>
                <span className="text-[10px] text-slate-500 block font-sans">
                  Ref: Salmon/Tamago/Kani
                </span>
              </div>

              {/* Nori */}
              <div className="bg-slate-950 p-3 rounded border border-slate-800 space-y-1">
                <span className="text-[11px] font-sans text-slate-400 block font-semibold">
                  Nori (Rumput Laut)
                </span>
                <div className="text-sm font-bold text-slate-100">
                  {summary.noriWeight.toFixed(1)}g
                </div>
                <div className="text-sky-300 font-bold text-xs">
                  {summary.noriKcal.toFixed(1)} kcal
                </div>
                <span className="text-[10px] text-slate-500 block font-sans">
                  Ref: Lembaran Kering
                </span>
              </div>

              {/* Sauce / Mayo */}
              <div className="bg-slate-950 p-3 rounded border border-slate-800 space-y-1">
                <span className="text-[11px] font-sans text-slate-400 block font-semibold">
                  Saus / Mayones
                </span>
                <div className="text-sm font-bold text-slate-100">
                  {summary.sauceWeight.toFixed(1)}g
                </div>
                <div className="text-sky-300 font-bold text-xs">
                  {summary.sauceKcal.toFixed(1)} kcal
                </div>
                <span className="text-[10px] text-slate-500 block font-sans">
                  Ref: FDC 173430
                </span>
              </div>
            </div>

            <div className="flex items-start gap-2 bg-slate-950/60 p-2 rounded border border-slate-800 text-[11px] text-slate-400 leading-relaxed font-sans">
              <Info className="w-3.5 h-3.5 text-sky-400 shrink-0 mt-0.5" />
              <p>
                Agregasi ini dihitung secara eksklusif dari hidangan berstatus aktif. Komponen <code className="text-emerald-300 font-mono">gunkan_nori</code> yang terserap (*subsumed*) tidak dijumlahkan dua kali untuk mencegah fenomena *double-counting*.
              </p>
            </div>
          </>
        )}
      </CardContent>
    </Card>
  );
};
