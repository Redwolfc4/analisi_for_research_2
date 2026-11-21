import React from "react";
import clsx from "clsx";
import { SectionCardProps } from "@/types";

export type { SectionCardProps };

export const SectionCard: React.FC<SectionCardProps> = ({
  title,
  description,
  icon,
  action,
  children,
  className,
  contentClassName,
}) => {
  return (
    <section
      className={clsx(
        "rounded-2xl bg-white dark:bg-[#0f172a] border border-slate-200/90 dark:border-slate-800 shadow-subtle dark:shadow-none overflow-hidden",
        className
      )}
    >
      <div className="px-5 py-4 border-b border-slate-100 dark:border-slate-800/80 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          {icon && <span className="text-[#E15B46] shrink-0">{icon}</span>}
          <div>
            <h3 className="font-semibold text-slate-900 dark:text-white text-sm">
              {title}
            </h3>
            {description && (
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-0.5">
                {description}
              </p>
            )}
          </div>
        </div>

        {action && <div className="self-start sm:self-auto shrink-0">{action}</div>}
      </div>

      <div className={clsx("p-5", contentClassName)}>{children}</div>
    </section>
  );
};

