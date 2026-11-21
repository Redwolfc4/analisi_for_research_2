"use client";

import React from "react";
import Link from "next/link";
import { Logo } from "@/components/layout/Logo";
import { useTheme } from "@/context/ThemeContext";
import { HealthResponse } from "@/types/api";
import { Button } from "@/components/ui/Button";
import {
  Sun,
  Moon,
  Server,
  Download,
  Menu,
  Globe,
} from "lucide-react";

interface HeaderProps {
  backendHealth: HealthResponse | null;
  isHealthChecking: boolean;
  onOpenExportDialog?: () => void;
  canExport?: boolean;
  activeTabTitle: string;
  onToggleSidebar?: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  backendHealth,
  isHealthChecking,
  onOpenExportDialog,
  canExport = false,
  activeTabTitle,
  onToggleSidebar,
}) => {
  const { theme, toggleTheme } = useTheme();

  return (
    <header className="sticky top-0 z-30 w-full h-16 bg-white/90 dark:bg-[#060913]/90 backdrop-blur-md border-b border-slate-200/80 dark:border-slate-800/80 transition-colors">
      <div className="max-w-7xl xl:max-w-screen-2xl 2xl:max-w-[1700px] w-full mx-auto px-4 sm:px-6 lg:px-8 h-full flex items-center justify-between gap-4">
        {/* Left: Mobile Toggle & Brand Logo & Breadcrumb */}
        <div className="flex items-center gap-3">
          {onToggleSidebar && (
            <button
              onClick={onToggleSidebar}
              className="lg:hidden p-2 rounded-xl text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors"
              aria-label="Toggle navigation menu"
            >
              <Menu className="w-5 h-5" />
            </button>
          )}

          <Link href="/" className="flex items-center gap-2">
            <Logo />
          </Link>

          {/* Section Breadcrumb Divider */}
          <div className="hidden md:flex items-center gap-2 pl-3 ml-3 border-l border-slate-200 dark:border-slate-800">
            <span className="text-xs font-medium text-slate-400 dark:text-slate-500">/</span>
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-700 dark:text-slate-300">
              {activeTabTitle}
            </span>
          </div>
        </div>

        {/* Center / Portal Link */}
        <div className="hidden lg:flex items-center gap-2">
          <Link
            href="/"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800/60 transition-colors"
          >
            <Globe className="w-3.5 h-3.5 text-[#E15B46]" />
            <span>Kembali ke Beranda</span>
          </Link>
        </div>

        {/* Right: Actions, Backend Health & Theme Toggle */}
        <div className="flex items-center gap-2.5 sm:gap-3">
          {/* Quick Export Trigger */}
          {canExport && onOpenExportDialog && (
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={onOpenExportDialog}
              className="hidden sm:inline-flex items-center border-[#E15B46]/40 text-[#E15B46] hover:bg-[#FFF1EE] dark:hover:bg-rose-950/40"
            >
              <Download className="w-3.5 h-3.5 mr-1.5" />
              Ekspor Laporan
            </Button>
          )}

          {/* Backend Status Pill */}
          <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-mono font-medium border bg-slate-100 dark:bg-slate-900 border-slate-200 dark:border-slate-800">
            <Server className="w-3.5 h-3.5 text-slate-500 dark:text-slate-400" />
            <span className="hidden sm:inline text-slate-500 dark:text-slate-400">FastAPI:</span>
            {backendHealth?.model_loaded ? (
              <span className="flex items-center gap-1.5 text-emerald-600 dark:text-emerald-400 font-semibold">
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                ONLINE
                <span className="hidden md:inline text-[10px] text-slate-400 font-normal">
                  ({backendHealth.device.toUpperCase()})
                </span>
              </span>
            ) : (
              <span className="flex items-center gap-1.5 text-rose-500 dark:text-rose-400">
                <span className="w-2 h-2 rounded-full bg-rose-500" />
                {isHealthChecking ? "CHECKING..." : "OFFLINE"}
              </span>
            )}
          </div>

          {/* Theme Toggle Button (Light / Dark) */}
          <button
            onClick={toggleTheme}
            className="p-2 rounded-lg border border-slate-200 dark:border-slate-800 bg-slate-100 dark:bg-slate-900 text-slate-700 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white hover:bg-slate-200 dark:hover:bg-slate-800 transition-colors shadow-subtle"
            title={theme === "dark" ? "Ganti ke Mode Terang (Light Mode)" : "Ganti ke Mode Gelap (Dark Mode)"}
            aria-label="Toggle theme mode"
          >
            {theme === "dark" ? (
              <Sun className="w-4 h-4 text-amber-400 transition-transform duration-200 hover:rotate-45" />
            ) : (
              <Moon className="w-4 h-4 text-slate-700 transition-transform duration-200 hover:-rotate-12" />
            )}
          </button>
        </div>
      </div>
    </header>
  );
};

