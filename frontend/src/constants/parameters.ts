/**
 * Analysis Hyperparameters & Bounds Constants
 * ===========================================
 */

import { AnalysisParameters } from "@/types/api";

export const DEFAULT_ANALYSIS_PARAMETERS: AnalysisParameters = {
  confThresh: 0.30,
  iouThresh: 0.55,
  containmentThresh: 0.4,
  baselineMethod: "B2",
  autoMode: false,
};

export const PARAMETER_BOUNDS = {
  confThresh: { min: 0.01, max: 0.95, step: 0.01, label: "Detection Confidence Threshold" },
  iouThresh: { min: 0.05, max: 0.95, step: 0.01, label: "NMS IoU Threshold" },
  containmentThresh: { min: 0.05, max: 0.95, step: 0.01, label: "Containment ratio (no effect in the current model)" },
} as const;

