"use client";

import React from "react";
import { ViewHeaderProps } from "@/types";

export type { ViewHeaderProps };

export const ViewHeader: React.FC<ViewHeaderProps> = ({
  title,
  subtitle,
  badge,
  icon: Icon,
  actions,
}) => {
  return (
    <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-5 border-b border-slate-200/80 dark:border-slate-800/80 transition-colors w-full">
      <div className="flex items-start sm:items-center gap-3">
        {Icon && (
          <div className="p-2.5 rounded-xl bg-orange-50 dark:bg-rose-950/40 text-[#E15B46] dark:text-[#FF7A66] border border-[#FDBA74]/40 dark:border-rose-900/40 shrink-0">
            <Icon className="w-5 h-5" />
          </div>
        )}
        <div className="space-y-0.5">
          <div className="flex items-center gap-2">
            <h1 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
              {title}
            </h1>
            {badge && (
              <span className="px-2 py-0.5 text-[10px] font-mono font-semibold rounded-full bg-[#FFF1EE] dark:bg-rose-950/60 text-[#E15B46] dark:text-[#FF7A66] border border-[#FDBA74]/40 dark:border-rose-900/40">
                {badge}
              </span>
            )}
          </div>
          <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 font-normal">
            {subtitle}
          </p>
        </div>
      </div>

      {actions && (
        <div className="flex items-center gap-2.5 self-start sm:self-center shrink-0">
          {actions}
        </div>
      )}
    </div>
  );
};

