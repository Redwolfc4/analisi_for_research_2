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
import { StudioTab, StudioStoreState } from "@/types";

export type { StudioTab, StudioStoreState };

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

