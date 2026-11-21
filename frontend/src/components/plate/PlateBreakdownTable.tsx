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

  return (
    <Card>
      <CardHeader className="py-3 flex flex-row items-center justify-between">
        <div className="flex items-center gap-2">
          <Layers className="w-4 h-4 text-[#E15B46] dark:text-sky-400" />
          <CardTitle>Rincian Deteksi & Komposisi Resep</CardTitle>
        </div>
        <span className="text-xs font-mono text-slate-500">
          {filteredDetections.length} / {detections.length} Objek
        </span>
      </CardHeader>

      <CardContent className="p-0">
        {filteredDetections.length === 0 ? (
          <div className="p-4">
            <EmptyState
              description={`Tidak ada objek yang sesuai dengan filter kelas "${selectedClassFilter}".`}
            />
          </div>
        ) : (
          <div className="divide-y divide-slate-100 dark:divide-slate-800">
            {filteredDetections.map((item) => (
              <PlateDetectionRow
                key={item.detection_id}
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
