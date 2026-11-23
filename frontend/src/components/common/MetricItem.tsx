import React from "react";
import clsx from "clsx";
import { MetricVariant, MetricItemProps } from "@/types";

export type { MetricVariant, MetricItemProps };

const VARIANT_STYLES: Record<
  MetricVariant,
  { container: string; icon: string; value: string; unit: string }
> = {
  default: {
    container: "bg-slate-50 dark:bg-slate-950/70 border-slate-200 dark:border-slate-800",
    icon: "text-slate-500 dark:text-slate-400",
    value: "text-slate-800 dark:text-slate-100",
    unit: "text-slate-500 dark:text-slate-400",
  },
  primary: {
    container: "bg-sky-50 dark:bg-sky-950/20 border-sky-200 dark:border-sky-800/50",
    icon: "text-sky-600 dark:text-sky-400",
    value: "text-sky-700 dark:text-sky-300",
    unit: "text-sky-600/80 dark:text-sky-400/80",
  },
  accent: {
    container: "bg-[#FFF1EE] dark:bg-rose-950/30 border-[#FDBA74]/50 dark:border-rose-900/50",
    icon: "text-[#E15B46]",
    value: "text-[#E15B46] dark:text-[#FF7A66]",
    unit: "text-[#E15B46]/80 dark:text-[#FF7A66]/80",
  },
  warning: {
    container: "bg-amber-50 dark:bg-amber-950/20 border-amber-200 dark:border-amber-800/50",
    icon: "text-amber-600 dark:text-amber-400",
    value: "text-amber-700 dark:text-amber-300",
    unit: "text-amber-600/80 dark:text-amber-400/80",
  },
  success: {
    container: "bg-emerald-50 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-800/50",
    icon: "text-emerald-600 dark:text-emerald-400",
    value: "text-emerald-700 dark:text-emerald-300",
    unit: "text-emerald-600/80 dark:text-emerald-400/80",
  },
};

export const MetricItem: React.FC<MetricItemProps> = ({
  label,
  value,
  unit,
  icon,
  subtext,
  variant = "default",
  className,
  title,
}) => {
  const styles = VARIANT_STYLES[variant];

  return (
    <div
      title={title}
      className={clsx(
        "p-3 rounded-xl border transition-all text-xs space-y-1",
        styles.container,
        className
      )}
    >
      <div className="flex items-center gap-1.5 text-[11px] text-slate-500 dark:text-slate-400 font-medium">
        {icon && <span className={clsx("shrink-0", styles.icon)}>{icon}</span>}
        <span className="truncate">{label}</span>
      </div>

      <div className={clsx("text-lg font-bold font-mono tracking-tight", styles.value)}>
        {value}
        {unit && <span className={clsx("text-xs font-normal ml-1", styles.unit)}>{unit}</span>}
      </div>

      {subtext && <div className="text-[10px] text-slate-500 truncate">{subtext}</div>}
    </div>
  );
};

