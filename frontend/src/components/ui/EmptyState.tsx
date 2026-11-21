import React from "react";
import { clsx } from "clsx";
import { twMerge } from "tailwind-merge";
import { Inbox } from "lucide-react";
import { EmptyStateProps } from "@/types";

export type { EmptyStateProps };

export const EmptyState: React.FC<EmptyStateProps> = ({
  icon: Icon = Inbox,
  title,
  description,
  action,
  className,
  ...props
}) => {
  return (
    <div
      className={twMerge(
        clsx(
          "flex flex-col items-center justify-center p-8 text-center rounded-2xl bg-slate-50/50 dark:bg-slate-900/30 border border-dashed border-slate-200 dark:border-slate-800 text-sm space-y-2.5",
          className
        )
      )}
      {...props}
    >
      <div className="p-3.5 rounded-2xl bg-slate-100 dark:bg-slate-800 text-slate-400 dark:text-slate-500 mb-1">
        <Icon className="w-7 h-7" />
      </div>
      {title && (
        <h4 className="font-bold text-slate-800 dark:text-slate-100 text-base sm:text-lg">
          {title}
        </h4>
      )}
      <p className="text-slate-500 dark:text-slate-400 text-sm sm:text-base max-w-md leading-relaxed">
        {description}
      </p>
      {action && <div className="pt-2">{action}</div>}
    </div>
  );
};

