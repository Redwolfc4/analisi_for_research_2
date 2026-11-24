"use client";

import React, { useState, useRef, useEffect, useCallback } from "react";
import { createPortal } from "react-dom";
import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";
import { TooltipProps } from "@/types";

export type { TooltipProps };

export const Tooltip: React.FC<TooltipProps> = ({
  content,
  description,
  badge,
  children,
  side = "right",
  enabled = true,
  delayMs = 120,
  className,
}) => {
  const [isVisible, setIsVisible] = useState(false);
  const [coords, setCoords] = useState<{ top: number; left: number }>({ top: 0, left: 0 });
  const [mounted, setMounted] = useState(false);
  const triggerRef = useRef<HTMLDivElement>(null);
  const timeoutRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    setMounted(true);
    return () => {
      if (timeoutRef.current) clearTimeout(timeoutRef.current);
    };
  }, []);

  const updateCoordinates = useCallback(() => {
    if (!triggerRef.current) return;
    const rect = triggerRef.current.getBoundingClientRect();

    let top = 0;
    let left = 0;
    const offset = 12;

    switch (side) {
      case "right":
        top = rect.top + rect.height / 2;
        left = rect.right + offset;
        break;
      case "left":
        top = rect.top + rect.height / 2;
        left = rect.left - offset;
        break;
      case "top":
        top = rect.top - offset;
        left = rect.left + rect.width / 2;
        break;
      case "bottom":
        top = rect.bottom + offset;
        left = rect.left + rect.width / 2;
        break;
    }

    setCoords({ top, left });
  }, [side]);

  const handleMouseEnter = () => {
    if (!enabled) return;
    updateCoordinates();
    timeoutRef.current = setTimeout(() => {
      updateCoordinates();
      setIsVisible(true);
    }, delayMs);
  };

  const handleMouseLeave = () => {
    if (timeoutRef.current) clearTimeout(timeoutRef.current);
    setIsVisible(false);
  };

  // Close on scroll or window resize to prevent floating detached tooltips
  useEffect(() => {
    if (!isVisible) return;

    const handleScrollOrResize = () => {
      setIsVisible(false);
    };

    window.addEventListener("scroll", handleScrollOrResize, true);
    window.addEventListener("resize", handleScrollOrResize);

    return () => {
      window.removeEventListener("scroll", handleScrollOrResize, true);
      window.removeEventListener("resize", handleScrollOrResize);
    };
  }, [isVisible]);

  // Transform offset based on side
  const getTransformStyle = () => {
    switch (side) {
      case "right":
        return "translateY(-50%)";
      case "left":
        return "translate(-100%, -50%)";
      case "top":
        return "translate(-50%, -100%)";
      case "bottom":
        return "translate(-50%, 0)";
    }
  };

  const tooltipElement =
    mounted && isVisible && enabled ? (
      createPortal(
        <div
          role="tooltip"
          style={{
            position: "fixed",
            top: `${coords.top}px`,
            left: `${coords.left}px`,
            transform: getTransformStyle(),
            zIndex: 9999,
          }}
          className={twMerge(
            clsx(
              "pointer-events-none transition-all duration-150 ease-out",
              "animate-in fade-in zoom-in-95",
              "px-3 py-2 rounded-xl text-left shadow-2xl",
              "bg-slate-900/95 dark:bg-[#0f172a]/95 text-white",
              "border border-slate-700/80 dark:border-slate-800",
              "backdrop-blur-md max-w-xs",
              className
            )
          )}
        >
          {/* Arrow indicator */}
          {side === "right" && (
            <div className="absolute -left-1.5 top-1/2 -translate-y-1/2 w-3 h-3 bg-slate-900/95 dark:bg-[#0f172a]/95 border-l border-b border-slate-700/80 dark:border-slate-800 rotate-45" />
          )}
          {side === "left" && (
            <div className="absolute -right-1.5 top-1/2 -translate-y-1/2 w-3 h-3 bg-slate-900/95 dark:bg-[#0f172a]/95 border-r border-t border-slate-700/80 dark:border-slate-800 rotate-45" />
          )}
          {side === "top" && (
            <div className="absolute -bottom-1.5 left-1/2 -translate-x-1/2 w-3 h-3 bg-slate-900/95 dark:bg-[#0f172a]/95 border-r border-b border-slate-700/80 dark:border-slate-800 rotate-45" />
          )}
          {side === "bottom" && (
            <div className="absolute -top-1.5 left-1/2 -translate-x-1/2 w-3 h-3 bg-slate-900/95 dark:bg-[#0f172a]/95 border-l border-t border-slate-700/80 dark:border-slate-800 rotate-45" />
          )}

          {/* Content Body */}
          <div className="relative z-10 flex flex-col gap-0.5">
            <div className="flex items-center gap-1.5">
              <span className="text-xs font-semibold text-white tracking-wide">
                {content}
              </span>
              {badge && (
                <span className="px-1.5 py-0.2 text-[9px] font-mono font-bold rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/40">
                  {badge}
                </span>
              )}
            </div>

            {description && (
              <p className="text-[11px] text-slate-300 dark:text-slate-400 font-normal leading-tight">
                {description}
              </p>
            )}
          </div>
        </div>,
        document.body
      )
    ) : null;

  return (
    <div
      ref={triggerRef}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      onFocus={handleMouseEnter}
      onBlur={handleMouseLeave}
      className="w-full inline-block"
    >
      {children}
      {tooltipElement}
    </div>
  );
};

