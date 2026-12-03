/**
 * Sushi AI - Research Export Types
 * =================================
 * Type definitions for scientific data export, checksum manifests, and provenance metadata.
 */

import { InferenceResponse, PlateSummaryResponse, BaselineMethod } from "./api";

export interface ExportChecksums {
  input_image_sha256: string;
  json_export_sha256: string;
  csv_export_sha256: string;
  annotated_png_sha256: string;
}

export interface ScientificProvenanceMetadata {
  target_journal: "JOUTICA";
  study_phase: string;
  model_id?: string;
  model_architecture: string;
  model_checkpoint: string;
  checkpoint_sha256?: string;
  baseline_engine: BaselineMethod;
  conf_threshold: number;
  iou_threshold: number;
  containment_threshold: number;
  empirical_validation_status: string;
  estimate_type: string;
  provenance_schema: string;
  nutrition_provenance_summary?: Record<string, string>;
  erratum_5f_reference: string;
}

export interface ExportManifest {
  manifest_version: string;
  export_id: string;
  timestamp: string;
  client_environment: {
    user_agent: string;
    screen_resolution?: string;
  };
  scientific_metadata: ScientificProvenanceMetadata;
  plate_summary: PlateSummaryResponse;
  image_metadata: {
    filename: string;
    width: number;
    height: number;
    channels: number;
    inference_time_ms: number;
  };
  artifacts: {
    json_filename: string;
    csv_filename: string;
    annotated_png_filename: string;
    input_image_filename: string;
  };
  checksums: ExportChecksums;
  reproducibility_boundary_statement: string;
}

export interface ExportBundleResult {
  exportId: string;
  timestamp: string;
  jsonText: string;
  csvText: string;
  annotatedImageBlob: Blob;
  manifest: ExportManifest;
  manifestText: string;
  checksums: ExportChecksums;
}

export interface ExportOptions {
  inferenceResponse: InferenceResponse;
  inputImageBlob: Blob;
  inputImageFilename: string;
  imageElement?: HTMLImageElement | null;
}

export interface SerializedResearchJson {
  schema_version: string;
  exported_at: string;
  source_pipeline: string;
  inference: InferenceResponse;
}

export interface BuildManifestParams {
  exportId: string;
  timestamp: string;
  inference: InferenceResponse;
  inputImageFilename: string;
  checksums: ExportChecksums;
  clientUserAgent?: string;
}

export interface GenerateFullExportPackageParams {
  inference: InferenceResponse;
  inputImageBlob: Blob;
  inputImageFilename: string;
  imageElement?: HTMLImageElement | null;
}

export interface RenderAnnotationOptions {
  imageSource: CanvasImageSource;
  width: number;
  height: number;
  detections: import("./api").DishDetectionItem[];
}


