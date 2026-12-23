/**
 * Sushi AI - API Data Contracts
 * ==============================
 * Strict TypeScript types mirroring FastAPI OpenAPI schemas exactly.
 */

export type BaselineMethod = "B0" | "B1" | "B2";

export type ExecutionStatus = "SUCCESS" | "WARNING" | "FAILED";

export type EstimateType =
  | "DIRECT_WHOLE_DISH"
  | "COMPUTED_SUM_OF_PARTS"
  | "RECIPE_PROXY"
  | "RECIPE_DERIVED_PROXY";

export type EmpiricalValidationStatus =
  | "RECIPE_DERIVED_PROXY"
  | "EMPIRICALLY_VALIDATED"
  | "UNVALIDATED_THEORETICAL"
  | "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH";

export interface MacroNutrients {
  protein_g: number | null;
  fat_g: number | null;
  carbohydrate_g: number | null;
}

export interface ComponentBreakdown {
  shari_weight_g: number;
  shari_kcal: number;
  shari_ref_id?: string | null;
  shari_energy_density_kcal_100g?: number | null;
  topping_weight_g: number;
  topping_name: string;
  topping_kcal: number;
  topping_ref_id?: string | null;
  topping_energy_density_kcal_100g?: number | null;
  nori_weight_g: number;
  nori_kcal: number;
  nori_ref_id?: string | null;
  nori_energy_density_kcal_100g?: number | null;
  sauce_weight_g: number;
  sauce_kcal: number;
  sauce_ref_id?: string | null;
  sauce_energy_density_kcal_100g?: number | null;
}

export interface DishDetectionItem {
  detection_id: number;
  detected_class: string;
  class_id: number;
  detection_confidence: number;
  bbox: [number, number, number, number]; // [x1, y1, x2, y2]
  estimated_quantity: number;
  reference_weight_g: number;
  actual_weight_g: number | null; // Always null until physical lab weigh-in
  estimated_kcal: number | null;
  contribution_to_total_kcal: number;
  excluded_from_total: boolean;
  is_suppressed?: boolean; // Derived or explicit convenience
  suppression_reason: string | null;
  components_breakdown: ComponentBreakdown | null;
  energy_scope?: "COMPLETE_RECIPE" | "BASE_WITHOUT_TOPPING";
  nutrition_provenance: string;
  weight_provenance: string;
  validity_status: string;
}

export interface PlateSummaryResponse {
  total_pieces_detected: number;
  total_estimated_weight_g: number;
  total_estimated_kcal: number | null;
  baseline_method: BaselineMethod;
  execution_status: ExecutionStatus;
  estimate_type: EstimateType;
  empirical_validation_status: EmpiricalValidationStatus;
  has_unverified_assumptions: boolean;
  has_missing_references: boolean;
  ground_truth_status: string;
}

export interface BaselineComparisonResponse {
  b0_direct_total_kcal: number | null;
  b0_coverage_pieces: string;
  b0_status: string;
  b1_composite_total_kcal: number | null;
  b1_status: string;
  b2_deconstructed_total_kcal: number | null;
  b2_status: string;
}

export interface ImageMetadataResponse {
  filename: string;
  width: number;
  height: number;
  channels: number;
  inference_time_ms: number;
  scale_factor?: number;
  is_auto_adapted?: boolean;
}

export interface InferenceParametersResponse {
  model_id?: string;
  model_name?: string;
  model_architecture?: string;
  model_checkpoint: string;
  checkpoint_sha256?: string;
  schema_path?: string;
  baseline_method: BaselineMethod;
  conf_thresh: number;
  iou_thresh: number;
  containment_thresh: number;
  auto_mode?: boolean;
  adaptation_strategy?: string;
  effective_conf_thresh?: number | null;
}

export interface ClientPerformanceMetrics {
  http_duration_ms: number;
  inference_time_ms: number;
  non_inference_request_time_approx_ms: number;
}

export interface CategorySummaryItem {
  detected_class: string;
  class_id: number;
  quantity: number;
  unit_weight_g: number;
  total_weight_g: number;
  unit_kcal?: number | null;
  total_kcal?: number | null;
  avg_confidence: number;
  energy_scope?: "COMPLETE_RECIPE" | "BASE_WITHOUT_TOPPING";
}

export interface InferenceAnalyzeResponse {
  status: ExecutionStatus;
  image_metadata: ImageMetadataResponse;
  parameters: InferenceParametersResponse;
  summary: PlateSummaryResponse;
  baseline_comparison: BaselineComparisonResponse;
  category_summary?: CategorySummaryItem[];
  detections: DishDetectionItem[];
  warnings: string[];
  client_performance?: ClientPerformanceMetrics;
}

export type InferenceResponse = InferenceAnalyzeResponse;

export interface HealthResponse {
  status: string;
  engine_status?: string;
  version?: string;
  api_version?: string;
  model_loaded: boolean;
  device: string;
  timestamp: string;
}

export interface ModelInfoResponse {
  active_model_id?: string;
  model_name: string;
  architecture: string;
  checkpoint_path: string;
  checkpoint_sha256?: string;
  task: string;
  trained_epochs: number;
  target_classes_count: number;
  canonical_classes: string[];
  performance_metrics: {
    mAP50: number;
    mAP50_95: number;
    precision: number;
    recall: number;
  };
  supported_baselines: string[];
  nutrition_standards: string[];
  scientific_notice: string;
}

export interface AnalysisParameters {
  confThresh: number;
  iouThresh: number;
  containmentThresh: number;
  baselineMethod: BaselineMethod;
  autoMode?: boolean;
}

export interface ApiClientOptions {
  baseUrl?: string;
  timeoutMs?: number;
}

