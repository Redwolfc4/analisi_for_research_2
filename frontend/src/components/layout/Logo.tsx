"use client";

import React from "react";
import Image from "next/image";

interface LogoProps {
  className?: string;
  showSubtitle?: boolean;
}

export const Logo: React.FC<LogoProps> = ({
  className = "",
  showSubtitle = true,
}) => {
  return (
    <div className={`flex items-center gap-3 select-none ${className}`}>
      {/* Real Artisan Sushi Mark */}
      <div className="relative w-10 h-10 sm:w-11 sm:h-11 rounded-xl overflow-hidden shadow-sm border border-amber-200/60 dark:border-amber-900/40 bg-gradient-to-br from-amber-50 to-orange-100 dark:from-stone-900 dark:to-stone-950 flex items-center justify-center p-0.5 shrink-0 transition-transform hover:scale-105">
        <Image
          src="/images/sushi-logo.svg"
          alt="Sushi AI Logo"
          width={44}
          height={44}
          priority
          className="w-full h-full object-contain"
        />
      </div>

      {/* Brand Typography */}
      <div className="flex flex-col">
        <div className="flex items-center gap-2">
          <span className="font-extrabold text-lg sm:text-xl tracking-tight text-slate-900 dark:text-white">
            Sushi<span className="text-[#E15B46]">AI</span>
          </span>
          <span className="px-1.5 py-0.5 text-[10px] font-mono font-semibold rounded bg-[#FFF1EE] dark:bg-rose-950/60 text-[#E15B46] border border-[#FDBA74]/50 dark:border-rose-800/60">
            v1.1
          </span>
        </div>
        {showSubtitle && (
          <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400 tracking-normal -mt-0.5">
            Research & Vision Studio
          </span>
        )}
      </div>
    </div>
  );
};

