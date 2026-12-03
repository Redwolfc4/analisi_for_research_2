/**
 * Component Props Contracts
 * =========================
 * Strongly-typed props contracts for all UI primitives, composite cards, controls, layouts, and views.
 */

import React from "react";
import {
  AnalysisParameters,
  ComponentBreakdown,
  DishDetectionItem,
  HealthResponse,
  InferenceAnalyzeResponse,
  InferenceResponse,
  ModelInfoResponse,
  PlateSummaryResponse,
} from "./api";
import { StudioTab } from "./studio";

// --- UI Primitives ---

export interface AlertProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: "default" | "info" | "warning" | "destructive" | "success";
  icon?: React.ComponentType<{ className?: string }>;
}

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: "default" | "success" | "warning" | "danger" | "info" | "outline";
  size?: "sm" | "md";
}

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "outline" | "danger" | "ghost";
  size?: "sm" | "md" | "lg";
  isLoading?: boolean;
}

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> {
  children?: React.ReactNode;
}

export interface EmptyStateProps extends React.HTMLAttributes<HTMLDivElement> {
  icon?: React.ComponentType<{ className?: string }>;
  title?: string;
  description: string;
  action?: React.ReactNode;
}

export interface ProgressProps extends React.HTMLAttributes<HTMLDivElement> {
  value: number;
  max?: number;
  variant?: "default" | "primary" | "success" | "warning" | "danger";
  size?: "sm" | "md" | "lg";
  indicatorClassName?: string;
}

export interface TooltipProps {
  content: React.ReactNode;
  description?: string;
  badge?: string;
  children: React.ReactNode;
  side?: "right" | "left" | "top" | "bottom";
  align?: "start" | "center" | "end";
  enabled?: boolean;
  delayMs?: number;
  className?: string;
}

// --- Modal Primitives ---

export type ModalSize = "sm" | "md" | "lg" | "xl" | "2xl" | "3xl" | "4xl" | "5xl" | "full";

export interface ModalProps extends React.HTMLAttributes<HTMLDivElement> {
  isOpen: boolean;
  onClose: () => void;
  children?: React.ReactNode;
  size?: ModalSize;
  closeOnOverlayClick?: boolean;
  closeOnEsc?: boolean;
  overlayClassName?: string;
}

export interface ModalHeaderProps extends React.HTMLAttributes<HTMLDivElement> {
  onClose?: () => void;
  showCloseButton?: boolean;
}

export interface ModalTitleProps extends React.HTMLAttributes<HTMLHeadingElement> {
  as?: "h1" | "h2" | "h3" | "h4" | "h5" | "h6";
}

export interface ModalDescriptionProps extends React.HTMLAttributes<HTMLParagraphElement> {}

export interface ModalBodyProps extends React.HTMLAttributes<HTMLDivElement> {}

export interface ModalFooterProps extends React.HTMLAttributes<HTMLDivElement> {}

// --- Common & Composite Primitives ---

export type MetricVariant = "default" | "primary" | "warning" | "success" | "accent";

export interface MetricItemProps {
  label: string;
  value: React.ReactNode;
  unit?: string;
  icon?: React.ReactNode;
  subtext?: React.ReactNode;
  variant?: MetricVariant;
  className?: string;
  title?: string;
}

export interface SectionCardProps {
  title: string;
  description?: string;
  icon?: React.ReactNode;
  action?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
  contentClassName?: string;
}

// --- Layout Components ---

export interface HeaderProps {
  backendHealth: HealthResponse | null;
  isHealthChecking: boolean;
  onOpenExportDialog?: () => void;
  canExport?: boolean;
  activeTabTitle: string;
  onToggleSidebar?: () => void;
  isSidebarOpen?: boolean;
}

export interface LogoProps {
  className?: string;
  showSubtitle?: boolean;
}

export interface PageContainerProps {
  children: React.ReactNode;
  className?: string;
}

export interface SidebarProps {
  activeTab: StudioTab;
  onSelectTab: (tab: StudioTab) => void;
  isOpen?: boolean;
  onCloseMobile?: () => void;
  isCollapsed?: boolean;
  onToggleCollapse?: () => void;
  hasActiveInference?: boolean;
  activeModelId?: string;
}

export interface SiteHeaderProps {
  backendHealth?: HealthResponse | null;
  isHealthChecking?: boolean;
}

export interface ViewHeaderProps {
  title: string;
  subtitle: string;
  badge?: string;
  icon?: React.ComponentType<{ className?: string }>;
  actions?: React.ReactNode;
}

// --- Controls & Dialogs ---

export interface ImageDropzoneProps {
  selectedFile: File | null;
  previewUrl: string | null;
  onFileSelect: (file: File | null) => void;
  disabled?: boolean;
}

export interface ParameterControlDrawerProps {
  parameters: AnalysisParameters;
  onChange: (params: Partial<AnalysisParameters>) => void;
  disabled?: boolean;
}

export interface ExportExperimentDialogProps {
  isOpen: boolean;
  onClose: () => void;
  inferenceResponse: InferenceResponse;
  inputImageBlob: Blob;
  inputImageFilename: string;
  imageElement?: HTMLImageElement | null;
}

// --- Editorial & Content ---

export interface SectionHeadingProps {
  badge?: string;
  title: string;
  description?: string;
  align?: "left" | "center";
}

// --- Plate & Nutrition Cards ---

export interface BaselineComparisonCardProps {
  comparison: import("./api").BaselineComparisonResponse;
}

export interface EnergyDistributionBarProps {
  detections: DishDetectionItem[];
  totalEstimatedKcal: number | null;
}

export interface IngredientBreakdownGridProps {
  components: ComponentBreakdown;
  className?: string;
}

export interface IngredientDeconstructionSummaryProps {
  detections: DishDetectionItem[];
}

export interface PlateDetectionRowProps {
  item: DishDetectionItem;
  isSelected: boolean;
  isHovered: boolean;
  onSelect: (id: number | null) => void;
  onHover: (id: number | null) => void;
}

export interface PlateBreakdownTableProps {
  detections: DishDetectionItem[];
  selectedDetectionId: number | null;
  hoveredDetectionId: number | null;
  onSelectDetection: (id: number | null) => void;
  onHoverDetection: (id: number | null) => void;
  selectedClassFilter?: string;
}

export interface PlateSummaryCardProps {
  summary: PlateSummaryResponse;
  baselineMethod: import("./api").BaselineMethod;
  latencyMs?: number;
}

// --- Scientific & Visualizer Panels ---

export interface MacroNutrientBarProps {
  macros: import("./api").MacroNutrients;
}

export interface ProvenanceBadgeProps {
  status: import("./api").EmpiricalValidationStatus;
}

export interface ScientificDiagnosticsPanelProps {
  inferenceResult: InferenceAnalyzeResponse | null;
  healthInfo: HealthResponse | null;
  modelInfo?: ModelInfoResponse | null;
}

export interface SushiCanvasVisualizerProps {
  imageUrl: string;
  detections: DishDetectionItem[];
  metadata?: import("./api").ImageMetadataResponse;
  selectedDetectionId: number | null;
  hoveredDetectionId: number | null;
  onSelectDetection: (id: number | null) => void;
  onHoverDetection: (id: number | null) => void;
  selectedClassFilter: string;
  onClassFilterChange: (className: string) => void;
  isLoading?: boolean;
}

// --- Studio Views ---

export interface AnalysisViewProps {
  isLoading: boolean;
  selectedFile: File | null;
  previewUrl: string | null;
  parameters: AnalysisParameters;
  result: InferenceAnalyzeResponse | null;
  error: string | null;
  backendHealth: HealthResponse | null;
  modelInfo: ModelInfoResponse | null;
  setFile: (file: File | null) => void;
  updateParameters: (newParams: Partial<AnalysisParameters>) => void;
  runAnalysis: () => Promise<void>;
  reset: () => void;
  selectedDetectionId?: number | null;
  hoveredDetectionId?: number | null;
  selectedClassFilter?: string;
  setSelectedDetectionId?: (id: number | null) => void;
  setHoveredDetectionId?: (id: number | null) => void;
  setSelectedClassFilter?: (className: string) => void;
  isExportDialogOpen?: boolean;
  setIsExportDialogOpen?: (isOpen: boolean) => void;
}

export interface DashboardViewProps {
  onSelectSample: (sampleUrl: string, sampleFilename: string) => Promise<void>;
  onNavigateToAnalysis: () => void;
  isAnalyzingSample?: boolean;
  backendHealth: HealthResponse | null;
  modelInfo: ModelInfoResponse | null;
}

export interface SettingsViewProps {
  parameters: AnalysisParameters;
  onChange: (params: Partial<AnalysisParameters>) => void;
  disabled?: boolean;
}
