/**
 * Sushi AI - Research JSON Serializer
 * ===================================
 * Serializes live FastAPI inference responses into reproducible scientific JSON.
 * Preserves strict null invariants (e.g. actual_weight_g: null).
 */

import { InferenceResponse } from "@/types/api";

export interface SerializedResearchJson {
  schema_version: string;
  exported_at: string;
  source_pipeline: string;
  inference: InferenceResponse;
}

/**
 * Serializes the complete inference response into an indented scientific JSON string.
 * Strictly preserves primitive `null` values without stripping or zero-defaulting.
 */
export function serializeInferenceToJson(
  inference: InferenceResponse,
  exportedAt?: string
): string {
  const payload: SerializedResearchJson = {
    schema_version: "sushi_ai_research_v1",
    exported_at: exportedAt || new Date().toISOString(),
    source_pipeline: "Sushi AI Hierarchical Multi-Stage (Option C) - YOLOv8n + B2",
    inference,
  };

  return JSON.stringify(payload, null, 2);
}

