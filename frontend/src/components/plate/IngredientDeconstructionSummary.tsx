import React, { useState } from "react";
import { DishDetectionItem } from "@/types/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { Layers, Info, ChevronDown, ChevronUp, Database } from "lucide-react";

interface IngredientDeconstructionSummaryProps {
  detections: DishDetectionItem[];
}

interface ToppingAttributionItem {
  name: string;
  weightG: number;
  energyKcal: number;
  refId: string;
  energyDensityKcal100g: number;
  piecesCount: number;
}

export const IngredientDeconstructionSummary: React.FC<
  IngredientDeconstructionSummaryProps
> = ({ detections }) => {
  const [showGranularToppings, setShowGranularToppings] = useState(false);

  // Aggregate component breakdown strictly from active (non-excluded) items
  const { summary, toppingsList } = React.useMemo(() => {
    let shariWeight = 0;
    let shariKcal = 0;
    let toppingWeight = 0;
    let toppingKcal = 0;
    let noriWeight = 0;
    let noriKcal = 0;
    let sauceWeight = 0;
    let sauceKcal = 0;
    let activePiecesWithBreakdown = 0;

    const toppingMap = new Map<string, ToppingAttributionItem>();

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

      // Granular topping grouping
      if (comp.topping_weight_g > 0 && comp.topping_name && comp.topping_name !== "None") {
        const key = comp.topping_name;
        const existing = toppingMap.get(key) || {
          name: comp.topping_name,
          weightG: 0,
          energyKcal: 0,
          refId: comp.topping_ref_id || "USDA FDC Reference",
          energyDensityKcal100g:
            comp.topping_energy_density_kcal_100g ??
            (comp.topping_weight_g > 0 ? (comp.topping_kcal / comp.topping_weight_g) * 100 : 0),
          piecesCount: 0,
        };
        existing.weightG += comp.topping_weight_g;
        existing.energyKcal += comp.topping_kcal;
        existing.piecesCount += 1;
        toppingMap.set(key, existing);
      }
    }

    const totalWeight = shariWeight + toppingWeight + noriWeight + sauceWeight;
    const totalKcal = shariKcal + toppingKcal + noriKcal + sauceKcal;

    return {
      summary: {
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
      },
      toppingsList: Array.from(toppingMap.values()),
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
                <div className="pt-1 border-t border-slate-800/60 text-[10px] text-slate-400 font-sans">
                  <span className="text-slate-200 font-mono block">USDA FDC 168930</span>
                  <span className="text-slate-500 text-[9px] block">130 kcal/100g</span>
                </div>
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
                <div className="pt-1 border-t border-slate-800/60 text-[10px] text-slate-400 font-sans">
                  <span className="text-amber-300 font-mono block">Multi-Source FDC</span>
                  <span className="text-slate-500 text-[9px] block">
                    {toppingsList.length} Bahan Spesifik
                  </span>
                </div>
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
                <div className="pt-1 border-t border-slate-800/60 text-[10px] text-slate-400 font-sans">
                  <span className="text-slate-200 font-mono block">MEXT Item 09004</span>
                  <span className="text-slate-500 text-[9px] block">297 kcal/100g</span>
                </div>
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
                <div className="pt-1 border-t border-slate-800/60 text-[10px] text-slate-400 font-sans">
                  <span className="text-slate-200 font-mono block">USDA FDC 171009</span>
                  <span className="text-slate-500 text-[9px] block">680 kcal/100g</span>
                </div>
              </div>
            </div>

            {/* Granular Toppings Breakdown Drawer */}
            {toppingsList.length > 0 && (
              <div className="bg-slate-950/80 rounded-lg border border-slate-800 p-3 space-y-2">
                <div
                  className="flex items-center justify-between cursor-pointer select-none"
                  onClick={() => setShowGranularToppings(!showGranularToppings)}
                >
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-300">
                    <Database className="w-3.5 h-3.5 text-amber-400" />
                    <span>Atribusi Provenans Kanonis Tiap Topping ({toppingsList.length} Bahan)</span>
                  </div>
                  <button
                    type="button"
                    className="text-slate-400 hover:text-slate-200 transition-colors p-0.5"
                  >
                    {showGranularToppings ? (
                      <ChevronUp className="w-4 h-4" />
                    ) : (
                      <ChevronDown className="w-4 h-4" />
                    )}
                  </button>
                </div>

                {showGranularToppings && (
                  <div className="space-y-1.5 pt-2 border-t border-slate-800/80 text-[11px] font-mono">
                    {toppingsList.map((top, idx) => (
                      <div
                        key={idx}
                        className="flex flex-col sm:flex-row sm:items-center justify-between p-2 rounded bg-slate-900/60 border border-slate-800 gap-1"
                      >
                        <div className="space-y-0.5">
                          <span className="font-semibold text-slate-200 block font-sans">
                            {top.name}{" "}
                            <span className="text-slate-400 text-[10px]">
                              ({top.piecesCount} potong)
                            </span>
                          </span>
                          <span className="text-amber-400/90 text-[10px] block">
                            Ref: {top.refId} • {top.energyDensityKcal100g.toFixed(0)} kcal/100g
                          </span>
                        </div>
                        <div className="text-right sm:text-right font-mono">
                          <span className="text-slate-100 font-bold block">{top.weightG.toFixed(1)}g</span>
                          <span className="text-sky-300 text-[10px] block">
                            {top.energyKcal.toFixed(2)} kcal
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            <div className="space-y-1.5">
              <div className="flex items-start gap-2 bg-slate-950/60 p-2 rounded border border-slate-800 text-[11px] text-slate-400 leading-relaxed font-sans">
                <Info className="w-3.5 h-3.5 text-sky-400 shrink-0 mt-0.5" />
                <p>
                  Agregasi ini dihitung secara eksklusif dari hidangan berstatus aktif. Komponen <code className="text-emerald-300 font-mono">gunkan_nori</code> yang terserap (*subsumed*) tidak dijumlahkan dua kali untuk mencegah fenomena *double-counting*.
                </p>
              </div>
              <div className="flex items-start gap-2 bg-slate-950/40 p-2 rounded border border-slate-800/80 text-[10px] text-slate-500 leading-relaxed font-sans">
                <span className="text-amber-400 font-bold shrink-0">Erratum 5F:</span>
                <p>
                  Bobot shari piring uji 0344 adalah 114.0g (3 potong <em>kappa_maki</em> @ 12g). Nilai 122.0g pada laporan Tahap 5F berasal dari estimasi skenario hipotetis awal 7 varian unik.
                </p>
              </div>
            </div>
          </>
        )}
      </CardContent>
    </Card>
  );
};
