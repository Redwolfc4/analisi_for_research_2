/**
 * Studio & Workspace Types
 * ========================
 * State definitions, navigation tabs, and inference hook return types.
 */

import { AnalysisParameters, InferenceAnalyzeResponse } from "./api";

export type StudioTab = "dashboard" | "analysis" | "train-data" | "settings";

export type InferenceStateStatus =
  | "idle"
  | "uploading"
  | "analyzing"
  | "success"
  | "error";

export interface UseSushiInferenceReturn {
  status: InferenceStateStatus;
  isLoading: boolean;
  selectedFile: File | null;
  previewUrl: string | null;
  parameters: AnalysisParameters;
  result: InferenceAnalyzeResponse | null;
  error: string | null;
  selectedDetectionId: number | null;
  hoveredDetectionId: number | null;
  selectedClassFilter: string;
  setFile: (file: File | null) => void;
  updateParameters: (newParams: Partial<AnalysisParameters>) => void;
  runAnalysis: () => Promise<void>;
  reset: () => void;
  setSelectedDetectionId: (id: number | null) => void;
  setHoveredDetectionId: (id: number | null) => void;
  setSelectedClassFilter: (className: string) => void;
}

export interface StudioStoreState {
  // Navigation & Layout
  activeTab: StudioTab;
  setActiveTab: (tab: StudioTab) => void;
  isSidebarCollapsed: boolean;
  toggleSidebarCollapse: () => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
  isMobileSidebarOpen: boolean;
  setMobileSidebarOpen: (open: boolean) => void;

  // Dialogs & Modals
  isExportDialogOpen: boolean;
  setIsExportDialogOpen: (open: boolean) => void;

  // Interactive Inspection & Canvas Sync State
  selectedDetectionId: number | null;
  hoveredDetectionId: number | null;
  selectedClassFilter: string;
  setSelectedDetectionId: (id: number | null) => void;
  setHoveredDetectionId: (id: number | null) => void;
  setSelectedClassFilter: (className: string) => void;
  resetSelection: () => void;
  resetAll: () => void;
}

export interface BackendMetadataState {
  health: import("./api").HealthResponse | null;
  modelInfo: import("./api").ModelInfoResponse | null;
  isLoading: boolean;
  isHealthy: boolean;
  error: string | null;
  refetch: () => Promise<void>;
}
