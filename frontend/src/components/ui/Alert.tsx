import React from "react";
import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";
import { AlertCircle, AlertTriangle, CheckCircle2, Info } from "lucide-react";
import { AlertProps } from "@/types";

export type { AlertProps };

export const Alert: React.FC<AlertProps> = ({
  children,
  className,
  variant = "default",
  icon: CustomIcon,
  ...props
}) => {
  const Icon = CustomIcon || (
    variant === "warning"
      ? AlertTriangle
      : variant === "destructive"
      ? AlertCircle
      : variant === "success"
      ? CheckCircle2
      : Info
  );

  const variantStyles = {
    default: "bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-200 border-slate-200 dark:border-slate-700",
    info: "bg-sky-50 dark:bg-sky-950/30 text-sky-800 dark:text-sky-300 border-sky-200 dark:border-sky-800/60",
    warning: "bg-amber-50 dark:bg-amber-950/30 text-amber-900 dark:text-amber-200 border-amber-200 dark:border-amber-800/60",
    destructive: "bg-rose-50 dark:bg-rose-950/30 text-rose-900 dark:text-rose-200 border-rose-200 dark:border-rose-800/60",
    success: "bg-emerald-50 dark:bg-emerald-950/30 text-emerald-900 dark:text-emerald-200 border-emerald-200 dark:border-emerald-800/60",
  };

  return (
    <div
      role="alert"
      className={twMerge(
        clsx(
          "relative w-full rounded-xl border p-3.5 text-xs flex items-start gap-3 transition-colors",
          variantStyles[variant],
          className
        )
      )}
      {...props}
    >
      <Icon className="w-4 h-4 shrink-0 mt-0.5" />
      <div className="flex-1 space-y-1">{children}</div>
    </div>
  );
};

export const AlertTitle: React.FC<React.HTMLAttributes<HTMLHeadingElement>> = ({
  children,
  className,
  ...props
}) => (
  <h5 className={twMerge(clsx("font-semibold leading-none tracking-tight text-xs", className))} {...props}>
    {children}
  </h5>
);

export const AlertDescription: React.FC<React.HTMLAttributes<HTMLParagraphElement>> = ({
  children,
  className,
  ...props
}) => (
  <div className={twMerge(clsx("text-[11px] leading-relaxed opacity-90", className))} {...props}>
    {children}
  </div>
);

