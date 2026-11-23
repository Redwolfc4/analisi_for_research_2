import React from "react";
import type { EnergyDistributionBarProps, ClassEnergyAggregate } from "@/types";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { getClassColor } from "@/lib/coordinate-math";
import { PieChart } from "lucide-react";

export type { EnergyDistributionBarProps, ClassEnergyAggregate };

export const EnergyDistributionBar: React.FC<EnergyDistributionBarProps> = ({
  detections,
  totalEstimatedKcal,
}) => {
  // Aggregate active detections by class
  const classAggregates = React.useMemo(() => {
    const map = new Map<string, { pieceCount: number; totalKcal: number }>();

    for (const det of detections) {
      // Exclude suppressed components or components explicitly excluded from total
      if (det.excluded_from_total) {
        continue;
      }

      const kcal = det.contribution_to_total_kcal ?? 0;
      const current = map.get(det.detected_class) || { pieceCount: 0, totalKcal: 0 };
      map.set(det.detected_class, {
        pieceCount: current.pieceCount + 1,
        totalKcal: current.totalKcal + kcal,
      });
    }

    const totalKcal = totalEstimatedKcal && totalEstimatedKcal > 0 ? totalEstimatedKcal : 0;

    const list: ClassEnergyAggregate[] = [];
    map.forEach((val, key) => {
      const percentage = totalKcal > 0 ? (val.totalKcal / totalKcal) * 100 : 0;
      list.push({
        className: key,
        pieceCount: val.pieceCount,
        totalKcal: val.totalKcal,
        percentage,
      });
    });

    // Sort descending by totalKcal
    return list.sort((a, b) => b.totalKcal - a.totalKcal);
  }, [detections, totalEstimatedKcal]);

  const hasEnergy = totalEstimatedKcal !== null && totalEstimatedKcal > 0 && classAggregates.length > 0;

  return (
    <Card className="border-slate-200 dark:border-slate-800">
      <CardHeader className="py-3 flex flex-row items-center justify-between">
        <div className="flex items-center gap-2">
          <PieChart className="w-4 h-4 text-[#E15B46] dark:text-sky-400" />
          <CardTitle>Distribusi Kontribusi Energi per Kelas</CardTitle>
        </div>
        <span className="text-xs font-mono text-slate-500">
          {classAggregates.length} Kelas Aktif
        </span>
      </CardHeader>

      <CardContent className="space-y-4">
        {!hasEnergy ? (
          <div className="text-xs text-slate-500 text-center py-4">
            Tidak ada data kontribusi energi yang tersedia untuk dianalisis.
          </div>
        ) : (
          <>
            {/* Multi-segment stacked progress bar */}
            <div
              className="h-3 w-full bg-slate-100 dark:bg-slate-950 rounded-full overflow-hidden flex border border-slate-200 dark:border-slate-800"
              role="progressbar"
              aria-label="Distribusi energi per kelas sushi"
            >
              {classAggregates.map((item) => {
                const color = getClassColor(item.className);
                return (
                  <div
                    key={item.className}
                    style={{ width: `${item.percentage}%` }}
                    className={`h-full transition-all duration-300 ${color.bg.replace('/20', '')}`}
                    title={`${item.className}: ${item.totalKcal.toFixed(1)} kcal (${item.percentage.toFixed(1)}%)`}
                  />
                );
              })}
            </div>

            {/* List breakdown with percentage and kcal */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
              {classAggregates.map((item) => {
                const color = getClassColor(item.className);
                return (
                  <div
                    key={item.className}
                    className="flex items-center justify-between p-2 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800/80 font-mono"
                  >
                    <div className="flex items-center gap-2 overflow-hidden">
                      <span
                        className={`w-2.5 h-2.5 rounded-full shrink-0 ${color.border} ${color.bg}`}
                      />
                      <span className="text-slate-700 dark:text-slate-200 font-sans truncate font-medium">
                        {item.className}
                      </span>
                      <span className="text-slate-500 dark:text-slate-400 text-[10px]">
                        ({item.pieceCount} pcs)
                      </span>
                    </div>

                    <div className="text-right shrink-0 pl-2">
                      <span className="text-sky-700 dark:text-sky-300 font-bold">
                        {item.totalKcal.toFixed(1)} kcal
                      </span>
                      <span className="text-slate-500 dark:text-slate-400 ml-1.5 text-[11px]">
                        {item.percentage.toFixed(1)}%
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </>
        )}
      </CardContent>
    </Card>
  );
};

