import React from "react";
import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";
import { ProgressProps } from "@/types";

export type { ProgressProps };

export const Progress: React.FC<ProgressProps> = ({
  value,
  max = 100,
  variant = "primary",
  size = "md",
  className,
  indicatorClassName,
  ...props
}) => {
  const percentage = Math.min(100, Math.max(0, (value / max) * 100));

  const sizeStyles = {
    sm: "h-1.5",
    md: "h-2.5",
    lg: "h-4",
  };

  const variantStyles = {
    default: "bg-slate-600 dark:bg-slate-400",
    primary: "bg-[#E15B46]",
    success: "bg-emerald-500",
    warning: "bg-amber-500",
    danger: "bg-rose-500",
  };

  return (
    <div
      role="progressbar"
      aria-valuenow={value}
      aria-valuemin={0}
      aria-valuemax={max}
      className={twMerge(
        clsx(
          "w-full overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800 transition-colors",
          sizeStyles[size],
          className
        )
      )}
      {...props}
    >
      <div
        className={twMerge(
          clsx("h-full transition-all duration-300 ease-out rounded-full", variantStyles[variant], indicatorClassName)
        )}
        style={{ width: `${percentage}%` }}
      />
    </div>
  );
};

