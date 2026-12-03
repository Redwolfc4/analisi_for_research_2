"use client";

import React from "react";
import Link from "next/link";
import {
  LayoutDashboard,
  Microscope,
  Database,
  Sliders,
  Cpu,
  ChevronLeft,
  Globe,
} from "lucide-react";
import { StudioTab, SidebarProps } from "@/types";
import { Tooltip } from "@/components/ui/Tooltip";

export type { StudioTab, SidebarProps };

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  onSelectTab,
  isOpen = false,
  onCloseMobile,
  isCollapsed = false,
  onToggleCollapse,
  hasActiveInference = false,
  activeModelId,
}) => {
  const menuItems: {
    id: StudioTab;
    label: string;
    description: string;
    icon: React.ComponentType<{ className?: string }>;
    badge?: string;
  }[] = [
      {
        id: "dashboard",
        label: "Dashboard",
        description: "Ringkasan model & metrik",
        icon: LayoutDashboard,
      },
      {
        id: "analysis",
        label: "Analysis",
        description: "Visualizer & estimasi porsi",
        icon: Microscope,
        badge: hasActiveInference ? "ACTIVE" : undefined,
      },
      {
        id: "train-data",
        label: "Train Data",
        description: "Dataset & resep kanonis",
        icon: Database,
      },
      {
        id: "settings",
        label: "Pengaturan",
        description: "Parameter inferensi & batas",
        icon: Sliders,
      },
    ];

  const handleTabClick = (tab: StudioTab) => {
    onSelectTab(tab);
    if (onCloseMobile) onCloseMobile();
  };

  return (
    <>
      {/* Mobile Backdrop with Smooth Fade */}
      <div
        className={`fixed top-20 bottom-0 inset-x-0 z-40 bg-slate-900/60 backdrop-blur-sm lg:hidden transition-opacity duration-300 ease-[cubic-bezier(0.2,0,0,1)] ${isOpen ? "opacity-100 pointer-events-auto" : "opacity-0 pointer-events-none"
          }`}
        onClick={onCloseMobile}
        aria-hidden="true"
      />

      {/* Sidebar Container with Smooth Horizontal Slide Transition */}
      <aside
        className={`fixed top-20 bottom-0 left-0 z-40 bg-white/95 dark:bg-[#0f172a]/95 backdrop-blur-md border-r border-slate-200/90 dark:border-slate-800 shadow-[4px_0_24px_-4px_rgba(0,0,0,0.06)] dark:shadow-[4px_0_24px_-4px_rgba(0,0,0,0.4)] transition-[width,transform] duration-300 ease-[cubic-bezier(0.2,0,0,1)] flex flex-col justify-between overflow-x-hidden ${isOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
          } ${isCollapsed ? "w-20" : "w-64"}`}
      >
        {/* Navigation Items */}
        <div className="p-3 space-y-5 overflow-y-auto overflow-x-hidden">
          {/* Main Menu Section */}
          <div className="space-y-1">
            {/* Studio Navigation Label - Smooth Slide */}
            <div
              className={`px-3 text-[10px] font-semibold tracking-wider text-slate-400 dark:text-slate-500 uppercase whitespace-nowrap overflow-hidden transition-all duration-300 ease-[cubic-bezier(0.2,0,0,1)] ${isCollapsed
                ? "opacity-0 -translate-x-6 max-h-0 py-0 pointer-events-none"
                : "opacity-100 translate-x-0 max-h-8 py-1.5"
                }`}
            >
              Studio Navigation
            </div>

            {menuItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <Tooltip
                  key={item.id}
                  content={item.label}
                  description={item.description}
                  badge={item.badge}
                  side="right"
                  enabled={isCollapsed}
                >
                  <button
                    onClick={() => handleTabClick(item.id)}
                    className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-left transition-all duration-200 group relative overflow-hidden ${isActive
                      ? "bg-[#FFF1EE] dark:bg-rose-950/40 text-[#E15B46] dark:text-[#FF7A66] font-semibold shadow-subtle border border-[#FDBA74]/40 dark:border-rose-900/50"
                      : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60"
                      }`}
                  >
                    {/* Icon Box */}
                    <div
                      className={`p-1.5 rounded-lg shrink-0 transition-all duration-200 ${isActive
                        ? "bg-[#E15B46] text-white shadow-sm shadow-orange-500/20"
                        : "bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 group-hover:text-slate-700 dark:group-hover:text-slate-200 group-hover:scale-105"
                        }`}
                    >
                      <Icon className="w-4 h-4" />
                    </div>

                    {/* Menu Label & Description with Smooth Left-Right Translation */}
                    <div
                      className={`flex-1 min-w-0 transition-all duration-300 ease-[cubic-bezier(0.2,0,0,1)] ${isCollapsed
                        ? "opacity-0 -translate-x-6 max-w-0 pointer-events-none"
                        : "opacity-100 translate-x-0 max-w-[200px]"
                        }`}
                    >
                      <div className="flex items-center justify-between gap-1">
                        <span className="text-sm truncate font-medium">{item.label}</span>
                        {item.badge && (
                          <span className="px-1.5 py-0.2 text-[9px] font-mono rounded bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 border border-emerald-300 dark:border-emerald-800 shrink-0">
                            {item.badge}
                          </span>
                        )}
                      </div>
                      <p className="text-[11px] font-normal text-slate-400 dark:text-slate-500 truncate">
                        {item.description}
                      </p>
                    </div>
                  </button>
                </Tooltip>
              );
            })}
          </div>

          {/* Return to Public Portal */}
          <div className="pt-2 border-t border-slate-100 dark:border-slate-800/80">
            <div
              className={`px-3 text-[10px] font-semibold tracking-wider text-slate-400 dark:text-slate-500 uppercase whitespace-nowrap overflow-hidden transition-all duration-300 ease-[cubic-bezier(0.2,0,0,1)] ${isCollapsed
                ? "opacity-0 -translate-x-6 max-h-0 py-0 pointer-events-none"
                : "opacity-100 translate-x-0 max-h-8 py-1.5"
                }`}
            >
              Navigasi Portal
            </div>

            <Tooltip
              content="Kembali ke Beranda"
              description="Portal utama & dokumentasi"
              side="right"
              enabled={isCollapsed}
            >
              <Link
                href="/"
                onClick={onCloseMobile}
                className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-left transition-all duration-200 group relative overflow-hidden text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800/60"
              >
                <div className="p-1.5 rounded-lg shrink-0 transition-all duration-200 bg-slate-100 dark:bg-slate-800 text-[#E15B46] dark:text-[#FF7A66] group-hover:scale-105">
                  <Globe className="w-4 h-4" />
                </div>

                <div
                  className={`flex-1 min-w-0 transition-all duration-300 ease-[cubic-bezier(0.2,0,0,1)] ${isCollapsed
                    ? "opacity-0 -translate-x-6 max-w-0 pointer-events-none"
                    : "opacity-100 translate-x-0 max-w-[200px]"
                    }`}
                >
                  <div className="text-sm truncate font-medium">Kembali ke Beranda</div>
                  <p className="text-[11px] font-normal text-slate-400 dark:text-slate-500 truncate">
                    Portal utama & dokumentasi
                  </p>
                </div>
              </Link>
            </Tooltip>
          </div>
        </div>

        {/* Footer / Model Identifier & Collapse Button */}
        <div className="p-3 border-t border-slate-200 dark:border-slate-800 space-y-2 overflow-hidden">
          {/* Active Weights Identifier Card - Smooth Slide */}
          <div
            className={`transition-all duration-300 ease-[cubic-bezier(0.2,0,0,1)] overflow-hidden ${isCollapsed
              ? "opacity-0 -translate-x-6 max-h-0 p-0 border-0 pointer-events-none"
              : "opacity-100 translate-x-0 max-h-24 p-2.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 text-xs"
              }`}
          >
            <div className="flex items-center gap-1.5 text-[11px] font-medium text-slate-500 dark:text-slate-400">
              <Cpu className="w-3.5 h-3.5 text-[#E15B46] shrink-0" />
              <span className="whitespace-nowrap">Active Weights:</span>
            </div>
            <div className="font-mono font-semibold text-[11px] text-slate-700 dark:text-slate-300 truncate mt-0.5" title={activeModelId || "Checking..."}>
              {activeModelId || "Checking..."}
            </div>
          </div>

          {/* Desktop Collapse Toggle Button */}
          {onToggleCollapse && (
            <Tooltip
              content={isCollapsed ? "Perlebar Sidebar" : "Sembunyikan Sidebar"}
              description={isCollapsed ? "Buka panel navigasi ke kanan" : "Tutup panel navigasi ke kiri"}
              side="right"
              enabled={isCollapsed}
            >
              <button
                onClick={onToggleCollapse}
                className={`hidden lg:flex w-full items-center p-2 rounded-xl text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/80 transition-all duration-200 text-xs font-medium group ${isCollapsed ? "justify-center" : "justify-between px-3"
                  }`}
                aria-label={isCollapsed ? "Buka Sidebar" : "Sembunyikan Sidebar"}
              >
                <span
                  className={`whitespace-nowrap transition-all duration-300 ease-[cubic-bezier(0.2,0,0,1)] overflow-hidden ${isCollapsed
                    ? "opacity-0 -translate-x-4 max-w-0 pointer-events-none"
                    : "opacity-100 translate-x-0 max-w-[160px]"
                    }`}
                >
                  Sembunyikan Sidebar
                </span>
                <div
                  className={`p-1 rounded-lg transition-transform duration-300 ease-[cubic-bezier(0.2,0,0,1)] ${isCollapsed
                    ? "rotate-180 bg-slate-100 dark:bg-slate-800 text-[#E15B46]"
                    : "rotate-0 text-slate-500 group-hover:text-slate-700 dark:group-hover:text-slate-200"
                    }`}
                >
                  <ChevronLeft className="w-4 h-4" />
                </div>
              </button>
            </Tooltip>
          )}
        </div>
      </aside>
    </>
  );
};

