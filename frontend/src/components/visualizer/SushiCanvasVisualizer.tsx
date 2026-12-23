"use client";

import { placeLabels } from "@/lib/label-placement";
import React, { useRef, useState, useEffect, useMemo } from "react";
import {
  calculateContainGeometry,
  getClassColor,
} from "@/lib/coordinate-math";
import { Badge } from "@/components/ui/Badge";
import { Eye, EyeOff, Layers, Filter, Loader2, Scan } from "lucide-react";

import {
  DishDetectionItem,
  RenderedGeometry,
  SushiCanvasVisualizerProps,
} from "@/types";

export type { SushiCanvasVisualizerProps };

/** The viewport has p-2 on every side; the photo frame has to fit inside it. */
const VIEWPORT_PADDING = 16;

export const SushiCanvasVisualizer: React.FC<SushiCanvasVisualizerProps> = ({
  imageUrl,
  detections,
  metadata,
  selectedDetectionId,
  hoveredDetectionId,
  onSelectDetection,
  onHoverDetection,
  selectedClassFilter,
  onClassFilterChange,
  isLoading = false,
}) => {
  const containerRef = useRef<HTMLDivElement | null>(null);
  const imageRef = useRef<HTMLImageElement | null>(null);

  const [containerSize, setContainerSize] = useState({ width: 0, height: 0 });
  const [imageNaturalSize, setImageNaturalSize] = useState({
    width: metadata?.width || 0,
    height: metadata?.height || 0,
  });

  const [showSuppressed, setShowSuppressed] = useState(true);
  const [showLabels, setShowLabels] = useState(true);

  // Responsive container observer with ResizeObserver to track sidebar toggle & viewport shifts
  useEffect(() => {
    const updateSize = () => {
      if (containerRef.current) {
        setContainerSize({
          width: containerRef.current.clientWidth - VIEWPORT_PADDING,
          height: containerRef.current.clientHeight - VIEWPORT_PADDING,
        });
      }
    };

    updateSize();

    let resizeObserver: ResizeObserver | null = null;
    if (typeof ResizeObserver !== "undefined" && containerRef.current) {
      resizeObserver = new ResizeObserver(() => {
        updateSize();
      });
      resizeObserver.observe(containerRef.current);
    }

    window.addEventListener("resize", updateSize);
    return () => {
      if (resizeObserver) resizeObserver.disconnect();
      window.removeEventListener("resize", updateSize);
    };
  }, []);

  // Update image natural dimensions when metadata arrives or when image finishes loading
  useEffect(() => {
    if (metadata?.width && metadata?.height) {
      setImageNaturalSize({
        width: metadata.width,
        height: metadata.height,
      });
    } else if (imageRef.current && imageRef.current.complete && imageRef.current.naturalWidth > 0) {
      setImageNaturalSize({
        width: imageRef.current.naturalWidth,
        height: imageRef.current.naturalHeight,
      });
    }
  }, [imageUrl, metadata]);

  const handleImageLoad = () => {
    if (imageRef.current) {
      setImageNaturalSize({
        width: imageRef.current.naturalWidth,
        height: imageRef.current.naturalHeight,
      });
      if (containerRef.current) {
        setContainerSize({
          width: containerRef.current.clientWidth - VIEWPORT_PADDING,
          height: containerRef.current.clientHeight - VIEWPORT_PADDING,
        });
      }
    }
  };

  const geometry: RenderedGeometry = useMemo(() => {
    return calculateContainGeometry(containerSize, imageNaturalSize);
  }, [containerSize, imageNaturalSize]);

  const isSuppressed = (d: DishDetectionItem) =>
    d.excluded_from_total || Boolean(d.suppression_reason) || Boolean(d.is_suppressed);

  // Distinct classes present in detections
  const availableClasses = useMemo(() => {
    const set = new Set<string>();
    for (const d of detections) {
      set.add(d.detected_class);
    }
    return Array.from(set).sort();
  }, [detections]);

  // Filter detections based on toggle and class filter
  const visibleDetections = useMemo(() => {
    return detections.filter((d) => {
      if (!showSuppressed && isSuppressed(d)) return false;
      if (selectedClassFilter !== "ALL" && d.detected_class !== selectedClassFilter) return false;
      return true;
    });
  }, [detections, showSuppressed, selectedClassFilter]);

  const hasValidNaturalDimensions = imageNaturalSize.width > 0 && imageNaturalSize.height > 0;

  const labelSpots = placeLabels(
    visibleDetections.map((det) => ({
      id: det.detection_id,
      bbox: det.bbox,
      text: `${det.detected_class} ${(det.detection_confidence * 100).toFixed(0)}%`,
    })),
    geometry.scale,
    imageNaturalSize.width,
    imageNaturalSize.height
  );

  return (
    <div className="flex flex-col h-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-2xl shadow-subtle dark:shadow-none overflow-hidden">
      {/* Visualizer Toolbar */}
      <div className="flex flex-wrap items-center justify-between px-4 py-3 bg-slate-50/80 dark:bg-slate-900 border-b border-slate-200 dark:border-slate-800 text-xs gap-2">
        <div className="flex items-center gap-2">
          <Layers className="w-4 h-4 text-[#E15B46] dark:text-sky-400" />
          <span className="font-semibold text-slate-800 dark:text-slate-200">Detections</span>
          {isLoading ? (
            <Badge variant="warning" size="sm" className="animate-pulse flex items-center gap-1.5 bg-[#FFF1EE] dark:bg-rose-950/60 text-[#E15B46] dark:text-[#FF7A66] border-[#FDBA74]/50 dark:border-rose-900/50">
              <Loader2 className="w-3 h-3 animate-spin" />
              <span>Running inference...</span>
            </Badge>
          ) : (
            <>
              <Badge variant="info" size="sm">
                {detections.filter((d) => !isSuppressed(d)).length} Counted
              </Badge>
              {detections.some((d) => isSuppressed(d)) && (
                <Badge variant="warning" size="sm">
                  {detections.filter((d) => isSuppressed(d)).length} Excluded
                </Badge>
              )}
            </>
          )}
        </div>

        <div className={`flex items-center gap-3 transition-opacity ${isLoading ? "pointer-events-none opacity-40" : ""}`}>
          {/* Class Filter Dropdown */}
          {availableClasses.length > 0 && (
            <div className="flex items-center gap-1.5 text-slate-600 dark:text-slate-300">
              <Filter className="w-3.5 h-3.5 text-slate-400" />
              <select
                value={selectedClassFilter}
                onChange={(e) => onClassFilterChange(e.target.value)}
                aria-label="Filter by sushi class"
                className="bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-lg px-2.5 py-1 text-xs text-slate-800 dark:text-slate-200 focus:outline-none focus:border-[#E15B46] dark:focus:border-sky-500 font-mono shadow-xs"
              >
                <option value="ALL">All classes ({detections.length})</option>
                {availableClasses.map((cls) => (
                  <option key={cls} value={cls}>
                    {cls}
                  </option>
                ))}
              </select>
            </div>
          )}

          <button
            type="button"
            onClick={() => setShowLabels(!showLabels)}
            className="flex items-center gap-1 text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-200 transition-colors"
            title="Show or hide class labels"
          >
            {showLabels ? <Eye className="w-3.5 h-3.5" /> : <EyeOff className="w-3.5 h-3.5" />}
            <span>Labels</span>
          </button>

          <button
            type="button"
            onClick={() => setShowSuppressed(!showSuppressed)}
            className="flex items-center gap-1 text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-200 transition-colors"
            title="Show detections left out of the total"
          >
            {showSuppressed ? (
              <Eye className="w-3.5 h-3.5 text-amber-500 dark:text-amber-400" />
            ) : (
              <EyeOff className="w-3.5 h-3.5" />
            )}
            <span>Excluded</span>
          </button>
        </div>
      </div>

      {/* Main Canvas Viewport */}
      <div
        ref={containerRef}
        className="relative flex-1 min-h-[380px] sm:min-h-[460px] flex items-center justify-center bg-slate-900 dark:bg-black/80 overflow-hidden select-none p-2"
      >
        {/* Rendered Image Inner Frame precisely matching scaled geometry */}
        <div
          className="relative max-h-full max-w-full flex items-center justify-center overflow-hidden rounded-lg"
          style={{
            width: geometry.renderedWidth > 0 ? `${geometry.renderedWidth}px` : "auto",
            height: geometry.renderedHeight > 0 ? `${geometry.renderedHeight}px` : "auto",
          }}
        >
          <img
            ref={imageRef}
            src={imageUrl}
            alt="Sushi inference preview"
            onLoad={handleImageLoad}
            className="w-full h-full block object-contain pointer-events-none"
          />

          {/* AI Scanning Line & Processing Overlay */}
          {isLoading && (
            <div className="absolute inset-0 z-40 flex flex-col items-center justify-center bg-slate-950/65 backdrop-blur-[2px] transition-all duration-300">
              {/* Laser Scanning Line sweeps across image */}
              <div className="absolute inset-0 pointer-events-none overflow-hidden">
                <div className="absolute left-0 right-0 h-[2.5px] bg-gradient-to-r from-transparent via-[#E15B46] to-transparent shadow-[0_0_18px_#E15B46] animate-laser-scan" />
              </div>

              {/* Central Processing Glass Card */}
              <div className="relative z-50 flex flex-col items-center gap-3 p-5 rounded-2xl bg-slate-900/90 border border-slate-700/80 shadow-2xl max-w-xs mx-4 text-center">
                <div className="relative flex items-center justify-center">
                  <div className="w-12 h-12 rounded-xl bg-[#FFF1EE] dark:bg-rose-950/60 border border-[#FDBA74]/50 dark:border-rose-900/50 flex items-center justify-center text-[#E15B46] shadow-sm">
                    <Scan className="w-6 h-6 animate-pulse" />
                  </div>
                  <div className="absolute -inset-1.5 rounded-xl border-2 border-dashed border-[#E15B46]/50 animate-spin" style={{ animationDuration: "6s" }} />
                </div>

                <div className="space-y-1">
                  <h4 className="text-xs sm:text-sm font-semibold text-white tracking-wide flex items-center justify-center gap-1.5">
                    <Loader2 className="w-3.5 h-3.5 text-[#E15B46] animate-spin" />
                    <span>Analyzing the photo</span>
                  </h4>
                  <p className="text-[11px] text-slate-300/80 leading-relaxed font-normal">
                    YOLOv8n is detecting the sushi pieces...
                  </p>
                </div>

                <div className="px-2.5 py-1 rounded-full bg-slate-800/80 border border-slate-700 text-[10px] font-mono text-slate-400 flex items-center gap-2">
                  <span className="w-1.5 h-1.5 rounded-full bg-amber-400 animate-ping" />
                  <span>Inference running</span>
                </div>
              </div>
            </div>
          )}

          {/* Empty state when no detections match */}
          {!isLoading && visibleDetections.length === 0 && detections.length > 0 && (
            <div className="absolute inset-0 flex items-center justify-center bg-slate-950/70 p-4 text-center">
              <p className="text-xs text-slate-400">
                No detection matches the class filter &quot;{selectedClassFilter}&quot;.
              </p>
            </div>
          )}

          {/* Bounding Box Overlay Layer (Pixel-perfect locked to image frame) */}
          {!isLoading && hasValidNaturalDimensions &&
            visibleDetections.map((det) => {
              const [x1, y1, x2, y2] = det.bbox;
              const leftPct = (x1 / imageNaturalSize.width) * 100;
              const topPct = (y1 / imageNaturalSize.height) * 100;
              const widthPct = ((x2 - x1) / imageNaturalSize.width) * 100;
              const heightPct = ((y2 - y1) / imageNaturalSize.height) * 100;

              const color = getClassColor(det.detected_class);
              const isSelected = selectedDetectionId === det.detection_id;
              const isHovered = hoveredDetectionId === det.detection_id;
              const suppressed = isSuppressed(det);
              const spot = labelSpots.get(det.detection_id);

              return (
                <div
                  key={det.detection_id}
                  tabIndex={0}
                  role="button"
                  aria-label={`Detection ${det.detected_class} #${det.detection_id}`}
                  onClick={() =>
                    onSelectDetection(isSelected ? null : det.detection_id)
                  }
                  onMouseEnter={() => onHoverDetection(det.detection_id)}
                  onMouseLeave={() => onHoverDetection(null)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" || e.key === " ") {
                      e.preventDefault();
                      onSelectDetection(isSelected ? null : det.detection_id);
                    }
                  }}
                  style={{
                    left: `${leftPct}%`,
                    top: `${topPct}%`,
                    width: `${widthPct}%`,
                    height: `${heightPct}%`,
                  }}
                  className={`absolute cursor-pointer transition-all border-2 focus:outline-none ${suppressed
                    ? "border-emerald-500/80 border-dashed bg-emerald-500/10 hover:bg-emerald-500/20"
                    : `${color.border} ${color.bg} hover:border-white hover:bg-white/20`
                    } ${isSelected
                      ? "ring-2 ring-white border-white scale-[1.01] z-30"
                      : isHovered
                        ? "ring-2 ring-sky-300 border-sky-300 scale-[1.005] z-20"
                        : "z-10"
                    }`}
                >
                  {/* Box Tag/Label */}
                  {showLabels && (
                    <div
                      className={`absolute ${spot?.below ? "top-full mt-0.5" : "-top-6"} ${spot?.alignRight ? "right-0" : "left-0"} px-1.5 py-0.5 text-[10px] font-mono font-medium rounded shadow flex items-center gap-1 whitespace-nowrap z-20 ${suppressed
                        ? "bg-slate-900/95 text-emerald-300 border border-emerald-600/60"
                        : "bg-slate-900/95 text-slate-100 border border-slate-700"
                        }`}
                    >
                      <span className="font-semibold">{det.detected_class}</span>
                      <span className="opacity-80">
                        {(det.detection_confidence * 100).toFixed(0)}%
                      </span>
                      {suppressed && (
                        <span className="text-[9px] text-amber-400 font-sans">
                          [excluded]
                        </span>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
        </div>
      </div>

      {/* Canvas Footer Status */}
      <div className="px-4 py-2.5 bg-slate-50/80 dark:bg-slate-950 border-t border-slate-200 dark:border-slate-900 text-[11px] text-slate-600 dark:text-slate-400 flex justify-between items-center font-mono">
        <div>
          Original size: {imageNaturalSize.width} × {imageNaturalSize.height} px
        </div>
        <div>
          Display scale: {(geometry.scale * 100).toFixed(1)}% | Size: (
          {geometry.renderedWidth.toFixed(0)} × {geometry.renderedHeight.toFixed(0)} px)
        </div>
      </div>
    </div>
  );
};
