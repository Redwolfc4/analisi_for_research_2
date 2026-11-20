"use client";

import React from "react";
import { DishDetectionItem } from "@/types/api";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { getClassColor } from "@/lib/coordinate-math";
import { Layers } from "lucide-react";

interface PlateBreakdownTableProps {
  detections: DishDetectionItem[];
  selectedDetectionId: number | null;
  hoveredDetectionId: number | null;
  onSelectDetection: (id: number | null) => void;
  onHoverDetection: (id: number | null) => void;
  selectedClassFilter?: string;
}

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
          <Layers className="w-4 h-4 text-sky-400" />
          <CardTitle>Rincian Deteksi & Komposisi Resep</CardTitle>
        </div>
        <span className="text-xs font-mono text-slate-500">
          {filteredDetections.length} / {detections.length} Objek
        </span>
      </CardHeader>

      <CardContent className="p-0">
        {filteredDetections.length === 0 ? (
          <div className="p-6 text-center text-xs text-slate-500">
            Tidak ada objek yang sesuai dengan filter kelas &quot;{selectedClassFilter}&quot;.
          </div>
        ) : (
          <div className="divide-y divide-slate-800">
            {filteredDetections.map((item) => {
              const isSelected = selectedDetectionId === item.detection_id;
              const isHovered = hoveredDetectionId === item.detection_id;
              const color = getClassColor(item.detected_class);
              const comp = item.components_breakdown;
              const isSuppressed =
                item.excluded_from_total ||
                Boolean(item.suppression_reason) ||
                Boolean(item.is_suppressed);

              return (
                <div
                  key={item.detection_id}
                  tabIndex={0}
                  role="button"
                  aria-label={`Pilih deteksi #${item.detection_id} ${item.detected_class}`}
                  onClick={() =>
                    onSelectDetection(isSelected ? null : item.detection_id)
                  }
                  onMouseEnter={() => onHoverDetection(item.detection_id)}
                  onMouseLeave={() => onHoverDetection(null)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      onSelectDetection(isSelected ? null : item.detection_id);
                    }
                  }}
                  className={`p-3.5 transition-colors cursor-pointer focus:outline-none ${
                    isSelected
                      ? "bg-slate-800/90 ring-1 ring-sky-500"
                      : isHovered
                      ? "bg-slate-800/60"
                      : "hover:bg-slate-800/40 bg-slate-900/30"
                  } ${isSuppressed ? "opacity-75" : ""}`}
                >
                  {/* Header row */}
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span
                        className={`w-2.5 h-2.5 rounded-full ${color.border} ${color.bg}`}
                      />
                      <span className="text-xs font-semibold text-slate-200">
                        #{item.detection_id} {item.detected_class}
                      </span>
                      <Badge variant="outline" size="sm">
                        {(item.detection_confidence * 100).toFixed(1)}%
                      </Badge>
                      {isSuppressed && (
                        <Badge variant="warning" size="sm">
                          {item.suppression_reason || "DISUPRESI"}
                        </Badge>
                      )}
                    </div>

                    <div className="text-right font-mono">
                      <div className="text-xs font-bold text-sky-400">
                        {isSuppressed
                          ? "null (Dikecualikan)"
                          : item.estimated_kcal !== null
                          ? `${item.estimated_kcal.toFixed(2)} kcal`
                          : "null (Tidak ada)"}
                      </div>
                      <div className="text-[10px] text-slate-500">
                        Ref: {item.reference_weight_g.toFixed(1)}g | Fisik:{" "}
                        <span className="text-amber-400/80">
                          {item.actual_weight_g === null ? "null" : `${item.actual_weight_g}g`}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Subsumed gunkan_nori diagnostic note (Strict Rule Section F) */}
                  {isSuppressed && (
                    <div className="mt-2 text-[11px] text-amber-300/90 bg-amber-950/20 p-2 rounded border border-amber-900/40 font-mono leading-relaxed">
                      Komponen ini dikecualikan dari perhitungan total. Nilai kalori individual tidak ditentukan (alasan: {item.suppression_reason || "SUBSUMED_INTO_GUNKAN_DISH"}).
                    </div>
                  )}

                  {/* Component breakdown (Recipe Parts - B2) */}
                  {comp && !isSuppressed && (
                    <div className="mt-2.5 pl-4 border-l-2 border-slate-800 space-y-1 text-xs">
                      <div className="text-[10px] font-semibold text-slate-500 uppercase tracking-wider">
                        Komposisi Bahan (Formula B2):
                      </div>
                      <div className="grid grid-cols-2 gap-1.5 font-mono text-[11px] text-slate-400">
                        <div className="bg-slate-950/50 p-1.5 rounded">
                          <span className="text-slate-300 font-medium">Topping ({comp.topping_name}):</span>{" "}
                          {comp.topping_weight_g.toFixed(1)}g ({comp.topping_kcal.toFixed(1)} kcal)
                        </div>
                        <div className="bg-slate-950/50 p-1.5 rounded">
                          <span className="text-slate-300 font-medium">Shari:</span>{" "}
                          {comp.shari_weight_g.toFixed(1)}g ({comp.shari_kcal.toFixed(1)} kcal)
                        </div>
                        {comp.nori_weight_g > 0 && (
                          <div className="bg-slate-950/50 p-1.5 rounded">
                            <span className="text-slate-300 font-medium">Nori:</span>{" "}
                            {comp.nori_weight_g.toFixed(1)}g ({comp.nori_kcal.toFixed(1)} kcal)
                          </div>
                        )}
                        {comp.sauce_weight_g > 0 && (
                          <div className="bg-slate-950/50 p-1.5 rounded">
                            <span className="text-slate-300 font-medium">Sauce/Mayo:</span>{" "}
                            {comp.sauce_weight_g.toFixed(1)}g ({comp.sauce_kcal.toFixed(1)} kcal)
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </CardContent>
    </Card>
  );
};
