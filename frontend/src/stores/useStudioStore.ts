/**
 * Sushi AI Studio - Global Client UI Store (Zustand)
 * ==================================================
 * Manages client UI states: navigation tabs, responsive sidebar, dialog visibility,
 * and cross-component detection selection & hover synchronization.
 *
 * Strict Separation: Server inference results and backend health remain in API hooks/caches
 * and are not duplicated here.
 */

import { create } from "zustand";

export type StudioTab = "dashboard" | "analysis" | "train-data";

export interface StudioStoreState {
  // Navigation & Layout
  activeTab: StudioTab;
  isSidebarCollapsed: boolean;
  isMobileSidebarOpen: boolean;
  isExportDialogOpen: boolean;

  // Visualizer & Detection Selection
  selectedDetectionId: number | null;
  hoveredDetectionId: number | null;
  selectedClassFilter: string;

  // Actions
  setActiveTab: (tab: StudioTab) => void;
  toggleSidebarCollapse: () => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
  setMobileSidebarOpen: (open: boolean) => void;
  setIsExportDialogOpen: (open: boolean) => void;

  setSelectedDetectionId: (id: number | null) => void;
  setHoveredDetectionId: (id: number | null) => void;
  setSelectedClassFilter: (cls: string) => void;
  resetSelection: () => void;
  resetAll: () => void;
}

export const useStudioStore = create<StudioStoreState>((set) => ({
  activeTab: "analysis",
  isSidebarCollapsed: false,
  isMobileSidebarOpen: false,
  isExportDialogOpen: false,

  selectedDetectionId: null,
  hoveredDetectionId: null,
  selectedClassFilter: "ALL",

  setActiveTab: (activeTab) => set({ activeTab }),
  toggleSidebarCollapse: () =>
    set((state) => ({ isSidebarCollapsed: !state.isSidebarCollapsed })),
  setSidebarCollapsed: (isSidebarCollapsed) => set({ isSidebarCollapsed }),
  setMobileSidebarOpen: (isMobileSidebarOpen) => set({ isMobileSidebarOpen }),
  setIsExportDialogOpen: (isExportDialogOpen) => set({ isExportDialogOpen }),

  setSelectedDetectionId: (selectedDetectionId) => set({ selectedDetectionId }),
  setHoveredDetectionId: (hoveredDetectionId) => set({ hoveredDetectionId }),
  setSelectedClassFilter: (selectedClassFilter) => set({ selectedClassFilter }),
  resetSelection: () =>
    set({
      selectedDetectionId: null,
      hoveredDetectionId: null,
      selectedClassFilter: "ALL",
    }),
  resetAll: () =>
    set({
      activeTab: "analysis",
      isSidebarCollapsed: false,
      isMobileSidebarOpen: false,
      isExportDialogOpen: false,
      selectedDetectionId: null,
      hoveredDetectionId: null,
      selectedClassFilter: "ALL",
    }),
}));

