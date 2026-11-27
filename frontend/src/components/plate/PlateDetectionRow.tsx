import React from "react";
import { PlateDetectionRowProps } from "@/types";
import { Badge } from "@/components/ui/Badge";
import { Alert, AlertDescription } from "@/components/ui/Alert";
import { getClassColor } from "@/lib/coordinate-math";
import { IngredientBreakdownGrid } from "./IngredientBreakdownGrid";

export type { PlateDetectionRowProps };

export const PlateDetectionRow: React.FC<PlateDetectionRowProps> = ({
  item,
  isSelected,
  isHovered,
  onSelect,
  onHover,
}) => {
  const color = getClassColor(item.detected_class);
  const comp = item.components_breakdown;
  const isSuppressed =
    item.excluded_from_total ||
    Boolean(item.suppression_reason) ||
    Boolean(item.is_suppressed);

  return (
    <div
      tabIndex={0}
      role="button"
      aria-label={`Pilih deteksi #${item.detection_id} ${item.detected_class}`}
      onClick={() => onSelect(isSelected ? null : item.detection_id)}
      onMouseEnter={() => onHover(item.detection_id)}
      onMouseLeave={() => onHover(null)}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          onSelect(isSelected ? null : item.detection_id);
        }
      }}
      className={`p-3.5 transition-colors cursor-pointer focus:outline-none border-b border-slate-100 dark:border-slate-800/80 last:border-b-0 ${
        isSelected
          ? "bg-[#FFF1EE]/60 dark:bg-slate-800/90 ring-1 ring-[#E15B46] dark:ring-sky-500"
          : isHovered
          ? "bg-slate-50 dark:bg-slate-800/60"
          : "hover:bg-slate-50/80 dark:hover:bg-slate-800/40 bg-white dark:bg-slate-900/30"
      } ${isSuppressed ? "opacity-75" : ""}`}
    >
      {/* Header row */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span
            className={`w-2.5 h-2.5 rounded-full ${color.border} ${color.bg}`}
          />
          <span className="text-xs font-semibold text-slate-800 dark:text-slate-200">
            {item.estimated_quantity > 1
              ? `${item.estimated_quantity}× ${item.detected_class}`
              : `#${item.detection_id} ${item.detected_class}`}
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
          <div className="text-xs font-bold text-[#E15B46] dark:text-sky-400">
            {isSuppressed
              ? "null (Dikecualikan)"
              : item.estimated_kcal !== null
              ? `${item.estimated_kcal.toFixed(2)} kcal`
              : "null (Tidak ada)"}
          </div>
          <div className="text-[10px] text-slate-500">
            Ref: {item.reference_weight_g.toFixed(1)}g | Fisik:{" "}
            <span className="text-amber-500 dark:text-amber-400/80">
              {item.actual_weight_g === null ? "null" : `${item.actual_weight_g}g`}
            </span>
          </div>
        </div>
      </div>

      {/* Subsumed diagnostic notice */}
      {isSuppressed && (
        <Alert variant="warning" className="mt-2 text-[11px] py-2">
          <AlertDescription className="font-mono">
            Komponen ini dikecualikan dari perhitungan total (alasan: {item.suppression_reason || "SUBSUMED_INTO_GUNKAN_DISH"}).
          </AlertDescription>
        </Alert>
      )}

      {/* Component breakdown (Recipe Parts - B2) */}
      {comp && !isSuppressed && <IngredientBreakdownGrid components={comp} />}
    </div>
  );
};

