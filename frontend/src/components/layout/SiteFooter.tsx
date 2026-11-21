"use client";

import React from "react";
import Link from "next/link";
import { Logo } from "@/components/layout/Logo";
import { FOOTER_SECTIONS } from "@/content/navigation";
import { Heart } from "lucide-react";

export const SiteFooter: React.FC = () => {
  return (
    <footer className="w-full border-t border-slate-200/80 dark:border-slate-800/80 bg-white dark:bg-[#060913] transition-colors mt-20">
      <div className="max-w-7xl xl:max-w-screen-2xl 2xl:max-w-[1700px] w-full mx-auto px-4 sm:px-6 lg:px-8 py-14 sm:py-16 space-y-12">
        {/* Top Editorial Row */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-8 lg:gap-12">
          {/* Brand Info & Mission (2 Cols on LG) */}
          <div className="lg:col-span-2 space-y-4">
            <Logo />
            <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-400 leading-relaxed font-normal">
              Platform komputasi visi & dekonstruksi porsi kuliner Jepang berbasis arsitektur{" "}
              <strong className="text-slate-900 dark:text-white font-semibold">YOLOv8n E2</strong>.
              Mendeteksi objek sushi bertingkat, mengisolasi komponen anatomis, dan menghitung estimasi
              energi deterministik dengan basis data resmi MEXT Japan dan USDA FoodData Central.
            </p>
          </div>

          {/* Nav Links Multi-Columns (4 Cols on LG) */}
          {FOOTER_SECTIONS.map((sec) => (
            <div key={sec.title} className="space-y-3">
              <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-900 dark:text-slate-200">
                {sec.title}
              </h4>
              <ul className="space-y-2">
                {sec.links.map((link) => (
                  <li key={link.label}>
                    <Link
                      href={link.href}
                      className="text-xs text-slate-600 dark:text-slate-400 hover:text-[#E15B46] dark:hover:text-[#FF7A66] transition-colors"
                    >
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        {/* Bottom Copyright & Disclaimer Row */}
        <div className="pt-8 border-t border-slate-100 dark:border-slate-800/80 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500 dark:text-slate-400">
          <div>
            © 2026 SushiAI Vision Studio. All rights reserved.
          </div>
          <div className="flex items-center gap-1 text-[11px]">
            <span>Dikembangkan dengan</span>
            <Heart className="w-3.5 h-3.5 text-[#E15B46] fill-[#E15B46]" />
            <span>menggunakan Next.js & YOLOv8n</span>
          </div>
        </div>
      </div>
    </footer>
  );
};

