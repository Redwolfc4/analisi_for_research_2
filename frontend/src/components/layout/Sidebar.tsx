"use client";

import React from "react";
import {
  LayoutDashboard,
  Microscope,
  Database,
  BookOpen,
  Cpu,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";

export type StudioTab = "dashboard" | "analysis" | "train-data";

interface SidebarProps {
  activeTab: StudioTab;
  onSelectTab: (tab: StudioTab) => void;
  isOpen?: boolean;
  onCloseMobile?: () => void;
  isCollapsed?: boolean;
  onToggleCollapse?: () => void;
  hasActiveInference?: boolean;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab,
  onSelectTab,
  isOpen = false,
  onCloseMobile,
  isCollapsed = false,
  onToggleCollapse,
  hasActiveInference = false,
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
  ];

  const handleTabClick = (tab: StudioTab) => {
    onSelectTab(tab);
    if (onCloseMobile) onCloseMobile();
  };

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-900/50 backdrop-blur-sm lg:hidden"
          onClick={onCloseMobile}
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={`fixed top-16 bottom-0 left-0 z-40 bg-white dark:bg-[#0f172a] border-r border-slate-200 dark:border-slate-800 transition-all duration-300 flex flex-col justify-between ${
          isOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        } ${isCollapsed ? "w-20" : "w-64"}`}
      >
        {/* Navigation Items */}
        <div className="p-3 space-y-6">
          {/* Main Menu Section */}
          <div className="space-y-1">
            {!isCollapsed && (
              <div className="px-3 py-1.5 text-[10px] font-semibold tracking-wider text-slate-400 dark:text-slate-500 uppercase">
                Studio Navigation
              </div>
            )}
            {menuItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => handleTabClick(item.id)}
                  title={isCollapsed ? item.label : undefined}
                  className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-left transition-all group ${
                    isActive
                      ? "bg-[#FFF1EE] dark:bg-rose-950/40 text-[#E15B46] dark:text-[#FF7A66] font-semibold shadow-subtle border border-[#FDBA74]/40 dark:border-rose-900/50"
                      : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60"
                  }`}
                >
                  <div
                    className={`p-1.5 rounded-lg shrink-0 transition-colors ${
                      isActive
                        ? "bg-[#E15B46] text-white"
                        : "bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 group-hover:text-slate-700 dark:group-hover:text-slate-200"
                    }`}
                  >
                    <Icon className="w-4 h-4" />
                  </div>

                  {!isCollapsed && (
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <span className="text-sm truncate">{item.label}</span>
                        {item.badge && (
                          <span className="px-1.5 py-0.2 text-[9px] font-mono rounded bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-400 border border-emerald-300 dark:border-emerald-800">
                            {item.badge}
                          </span>
                        )}
                      </div>
                      <p className="text-[11px] font-normal text-slate-400 dark:text-slate-500 truncate">
                        {item.description}
                      </p>
                    </div>
                  )}
                </button>
              );
            })}
          </div>

          {/* Research & Publications Section */}
          {!isCollapsed && (
            <div className="pt-2 border-t border-slate-100 dark:border-slate-800/80 space-y-1">
              <div className="px-3 py-1.5 text-[10px] font-semibold tracking-wider text-slate-400 dark:text-slate-500 uppercase">
                Scientific Context
              </div>
              <div className="px-3 py-2 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/70 dark:border-slate-800 text-xs space-y-1">
                <div className="flex items-center gap-1.5 font-semibold text-slate-700 dark:text-slate-300">
                  <BookOpen className="w-3.5 h-3.5 text-[#E15B46]" />
                  <span>Jurnal JOUTICA</span>
                </div>
                <p className="text-[11px] text-slate-500 dark:text-slate-400 leading-snug">
                  Evaluasi Deteksi Berbasis YOLOv8 & Analisis Sensitivitas Kalori Resep.
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Footer / Model Identifier & Collapse Button */}
        <div className="p-3 border-t border-slate-200 dark:border-slate-800 space-y-2">
          {!isCollapsed && (
            <div className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800 text-xs">
              <div className="flex items-center gap-1.5 text-[11px] font-medium text-slate-500 dark:text-slate-400">
                <Cpu className="w-3.5 h-3.5 text-[#E15B46]" />
                <span>Active Weights:</span>
              </div>
              <div className="font-mono font-semibold text-[11px] text-slate-700 dark:text-slate-300 truncate mt-0.5">
                E2_stage2_private11
              </div>
            </div>
          )}

          {/* Desktop Collapse Toggle */}
          {onToggleCollapse && (
            <button
              onClick={onToggleCollapse}
              className="hidden lg:flex w-full items-center justify-center p-2 rounded-lg text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors text-xs gap-1.5 font-medium"
              title={isCollapsed ? "Perlebar Sidebar" : "Ciutkan Sidebar"}
            >
              {isCollapsed ? (
                <ChevronRight className="w-4 h-4" />
              ) : (
                <>
                  <ChevronLeft className="w-4 h-4" />
                  <span>Sembunyikan Sidebar</span>
                </>
              )}
            </button>
          )}
        </div>
      </aside>
    </>
  );
};

