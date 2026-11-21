import { describe, it, expect, beforeEach } from "vitest";
import { useStudioStore } from "@/stores/useStudioStore";

describe("Zustand Global Studio Store Suite", () => {
  beforeEach(() => {
    useStudioStore.getState().resetAll();
  });

  it("should initialize with default layout and selection states", () => {
    const state = useStudioStore.getState();
    expect(state.activeTab).toBe("analysis");
    expect(state.isSidebarCollapsed).toBe(false);
    expect(state.isMobileSidebarOpen).toBe(false);
    expect(state.isExportDialogOpen).toBe(false);
    expect(state.selectedDetectionId).toBeNull();
    expect(state.hoveredDetectionId).toBeNull();
    expect(state.selectedClassFilter).toBe("ALL");
  });

  it("should switch tabs and toggle sidebar correctly", () => {
    const store = useStudioStore.getState();

    store.setActiveTab("dashboard");
    expect(useStudioStore.getState().activeTab).toBe("dashboard");

    store.toggleSidebarCollapse();
    expect(useStudioStore.getState().isSidebarCollapsed).toBe(true);

    store.toggleSidebarCollapse();
    expect(useStudioStore.getState().isSidebarCollapsed).toBe(false);

    store.setMobileSidebarOpen(true);
    expect(useStudioStore.getState().isMobileSidebarOpen).toBe(true);

    store.setIsExportDialogOpen(true);
    expect(useStudioStore.getState().isExportDialogOpen).toBe(true);
  });

  it("should manage visualizer detection selection and hover states", () => {
    const store = useStudioStore.getState();

    store.setSelectedDetectionId(101);
    store.setHoveredDetectionId(102);
    store.setSelectedClassFilter("aburi_salmon_nigiri");

    let current = useStudioStore.getState();
    expect(current.selectedDetectionId).toBe(101);
    expect(current.hoveredDetectionId).toBe(102);
    expect(current.selectedClassFilter).toBe("aburi_salmon_nigiri");

    // Reset only selection
    store.resetSelection();
    current = useStudioStore.getState();
    expect(current.selectedDetectionId).toBeNull();
    expect(current.hoveredDetectionId).toBeNull();
    expect(current.selectedClassFilter).toBe("ALL");
  });

  it("should reset all states back to initial defaults", () => {
    const store = useStudioStore.getState();

    store.setActiveTab("train-data");
    store.setSidebarCollapsed(true);
    store.setSelectedDetectionId(999);
    store.setIsExportDialogOpen(true);

    store.resetAll();

    const state = useStudioStore.getState();
    expect(state.activeTab).toBe("analysis");
    expect(state.isSidebarCollapsed).toBe(false);
    expect(state.isExportDialogOpen).toBe(false);
    expect(state.selectedDetectionId).toBeNull();
  });
});

