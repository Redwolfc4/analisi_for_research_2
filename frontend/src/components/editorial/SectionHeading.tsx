"use client";

import React from "react";

interface SectionHeadingProps {
  badge?: string;
  title: string;
  description?: string;
  align?: "left" | "center";
}

export const SectionHeading: React.FC<SectionHeadingProps> = ({
  badge,
  title,
  description,
  align = "left",
}) => {
  return (
    <div
      className={`space-y-3 max-w-3xl ${
        align === "center" ? "mx-auto text-center" : ""
      }`}
    >
      {badge && (
        <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-[#FFF1EE] dark:bg-rose-950/50 text-[#E15B46] dark:text-[#FF7A66] border border-[#FDBA74]/50 dark:border-rose-900/50">
          {badge}
        </span>
      )}
      <h2 className="text-2xl sm:text-3xl lg:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white leading-tight">
        {title}
      </h2>
      {description && (
        <p className="text-sm sm:text-base text-slate-600 dark:text-slate-300 leading-relaxed font-normal">
          {description}
        </p>
      )}
    </div>
  );
};

