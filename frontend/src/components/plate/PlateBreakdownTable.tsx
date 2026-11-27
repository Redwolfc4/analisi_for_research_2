"use client";

import React from "react";
import type { PlateBreakdownTableProps } from "@/types";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { Layers } from "lucide-react";
import { PlateDetectionRow } from "./PlateDetectionRow";

export type { PlateBreakdownTableProps };

export const PlateBreakdownTable: React.FC<PlateBreakdownTableProps> = ({
  detections,
  selectedDetectionId,
  hoveredDetectionId,
  onSelectDetection,
  onHoverDetection,
  selectedClassFilter = "ALL",
}) => {
  const filteredDetections = React.useMemo(() => {
    if (selectedClassFilter === "ALL") return detections;
    return detections.filter((d) => d.detected_class === selectedClassFilter);
  }, [detections, selectedClassFilter]);

  const groupedDetections = React.useMemo(() => {
    const groups = new Map<string, typeof filteredDetections>();
    for (const d of filteredDetections) {
      const list = groups.get(d.detected_class) ?? [];
      list.push(d);
      groups.set(d.detected_class, list);
    }
    return Array.from(groups.values()).map((items) => {
      if (items.length === 1) return items[0];
      const first = items[0];
      const qty = items.length;
      const totalWeight = items.reduce((acc, x) => acc + (x.reference_weight_g ?? 0), 0);
      const hasNullKcal = items.some((x) => x.estimated_kcal === null || x.estimated_kcal === undefined);
      const totalKcal = hasNullKcal
        ? null
        : Number(items.reduce((acc, x) => acc + (x.estimated_kcal ?? 0), 0).toFixed(2));
      const avgConf = items.reduce((acc, x) => acc + x.detection_confidence, 0) / qty;
      const comp = first.components_breakdown
        ? {
            ...first.components_breakdown,
            shari_weight_g: Number((first.components_breakdown.shari_weight_g * qty).toFixed(2)),
            shari_kcal: Number((first.components_breakdown.shari_kcal * qty).toFixed(2)),
            topping_weight_g: Number((first.components_breakdown.topping_weight_g * qty).toFixed(2)),
            topping_kcal: Number((first.components_breakdown.topping_kcal * qty).toFixed(2)),
            nori_weight_g: Number((first.components_breakdown.nori_weight_g * qty).toFixed(2)),
            nori_kcal: Number((first.components_breakdown.nori_kcal * qty).toFixed(2)),
            sauce_weight_g: Number((first.components_breakdown.sauce_weight_g * qty).toFixed(2)),
            sauce_kcal: Number((first.components_breakdown.sauce_kcal * qty).toFixed(2)),
          }
        : null;
      return {
        ...first,
        estimated_quantity: qty,
        detection_confidence: avgConf,
        reference_weight_g: Number(totalWeight.toFixed(2)),
        estimated_kcal: totalKcal,
        contribution_to_total_kcal: totalKcal ?? 0,
        components_breakdown: comp,
      };
    });
  }, [filteredDetections]);

  return (
    <Card>
      <CardHeader className="py-3 flex flex-row items-center justify-between">
        <div className="flex items-center gap-2">
          <Layers className="w-4 h-4 text-[#E15B46] dark:text-sky-400" />
          <CardTitle>Rincian Deteksi & Komposisi Resep</CardTitle>
        </div>
        <span className="text-xs font-mono text-slate-500">
          {groupedDetections.length} Kategori · {filteredDetections.length} Objek
        </span>
      </CardHeader>

      <CardContent className="p-0">
        {groupedDetections.length === 0 ? (
          <div className="p-4">
            <EmptyState
              description={`Tidak ada objek yang sesuai dengan filter kelas "${selectedClassFilter}".`}
            />
          </div>
        ) : (
          <div className="divide-y divide-slate-100 dark:divide-slate-800">
            {groupedDetections.map((item) => (
              <PlateDetectionRow
                key={item.detected_class}
                item={item}
                isSelected={selectedDetectionId === item.detection_id}
                isHovered={hoveredDetectionId === item.detection_id}
                onSelect={onSelectDetection}
                onHover={onHoverDetection}
              />
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
};
