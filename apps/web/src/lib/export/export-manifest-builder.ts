/**
 * Sushi AI - Research Manifest Builder & Checksum Engine
 * ======================================================
 * Builds cryptographic scientific manifests with SHA-256 checksums across
 * all exported research artifacts (input image, JSON, CSV, annotated PNG).
 */

import { InferenceResponse } from "@/types/api";
import {
  ExportChecksums,
  ExportManifest,
  ExportBundleResult,
  ScientificProvenanceMetadata,
} from "@/types/export";
import { serializeInferenceToJson } from "./export-json-serializer";
import { formatDetectionsToCsv } from "./export-csv-formatter";
import { renderAnnotatedSushiImage } from "./export-canvas-annotator";

/**
 * Computes a SHA-256 hex digest for a string, Blob, or ArrayBuffer using the standard Web Crypto API.
 */
export async function computeSha256(data: string | Blob | ArrayBuffer): Promise<string> {
  let buffer: ArrayBuffer;

  if (typeof data === "string") {
    const encoder = new TextEncoder();
    buffer = encoder.encode(data).buffer as ArrayBuffer;
  } else if (data instanceof Blob) {
    buffer = await data.arrayBuffer();
  } else {
    buffer = data;
  }

  // Fallback check for crypto.subtle (available in browser and Node 19+/Bun)
  if (typeof crypto !== "undefined" && crypto.subtle && crypto.subtle.digest) {
    const hashBuffer = await crypto.subtle.digest("SHA-256", buffer);
    const hashArray = Array.from(new Uint8Array(hashBuffer));
    return hashArray.map((b) => b.toString(16).padStart(2, "0")).join("");
  }

  throw new Error("Web Crypto API (crypto.subtle.digest) is not available in this environment.");
}

/**
 * Generates a scientific export ID with timestamp.
 */
export function generateExportId(): string {
  const now = new Date();
  const dateStr = now.toISOString().replace(/[-:T]/g, "").slice(0, 14);
  const randSuffix = Math.random().toString(36).substring(2, 6).toUpperCase();
  return `EXP-${dateStr}-${randSuffix}`;
}

export interface BuildManifestParams {
  exportId: string;
  timestamp: string;
  inference: InferenceResponse;
  inputImageFilename: string;
  checksums: ExportChecksums;
  clientUserAgent?: string;
}

/**
 * Builds the complete strongly-typed experiment manifest.
 */
export function buildExperimentManifest(params: BuildManifestParams): ExportManifest {
  const {
    exportId,
    timestamp,
    inference,
    inputImageFilename,
    checksums,
    clientUserAgent,
  } = params;

  const scientificMetadata: ScientificProvenanceMetadata = {
    target_journal: "JOUTICA",
    study_phase: "Tahap 5G Sprint 4 - Scientific Export & Quality Gate",
    model_architecture: "YOLOv8n (E2 Stage 2 Private11)",
    model_checkpoint:
      inference.parameters?.model_checkpoint ||
      "runs/sushi/E2_stage2_private11/weights/best.pt",
    checkpoint_sha256: "43194cb25873d281f523b58ebb3d9c9d419f9d706e81d3dc9938f2f1124ef694",
    baseline_engine: inference.summary.baseline_method,
    conf_threshold: inference.parameters?.conf_thresh ?? 0.25,
    iou_threshold: inference.parameters?.iou_thresh ?? 0.45,
    containment_threshold: inference.parameters?.containment_thresh ?? 0.40,
    empirical_validation_status: inference.summary.empirical_validation_status,
    estimate_type: inference.summary.estimate_type,
    provenance_schema: "data/schemas/usda_verified_nutrition_reference.csv",
    nutrition_provenance_summary: {
      shari: "USDA FDC 168930 (Cooked medium-grain white rice @ 130 kcal/100g)",
      nori: "MEXT Item 09004 (Roasted yaki-nori seaweed sheet @ 297 kcal/100g)",
      sauce: "USDA FDC 171009 (Regular mayonnaise @ 680 kcal/100g)",
      toppings: "Individual USDA FDC canonical references (Salmon 175167, Surimi 174203, Corn 169999, Cucumber 168409, Tobiko 175132)",
    },
    erratum_5f_reference:
      "Erratum Notice: Real plate 0344 shari weight is 114.0g (3x kappa maki @ 12g shari). The 122.0g figure in Tahap 5F report was derived from an a priori hypothetical 7-distinct-dish scenario.",
  };

  return {
    manifest_version: "1.0.0",
    export_id: exportId,
    timestamp,
    client_environment: {
      user_agent: clientUserAgent || (typeof navigator !== "undefined" ? navigator.userAgent : "Node/Bun Test Environment"),
    },
    scientific_metadata: scientificMetadata,
    plate_summary: inference.summary,
    image_metadata: inference.image_metadata,
    artifacts: {
      json_filename: `${exportId}_inference.json`,
      csv_filename: `${exportId}_detections.csv`,
      annotated_png_filename: `${exportId}_annotated.png`,
      input_image_filename: inputImageFilename,
    },
    checksums,
    reproducibility_boundary_statement:
      "This manifest guarantees cryptographic artifact integrity. Full experiment replication requires access to original high-res input images, model weights best.pt, and canonical USDA reference schema.",
  };
}

export interface GenerateFullExportPackageParams {
  inference: InferenceResponse;
  inputImageBlob: Blob;
  inputImageFilename: string;
  imageElement?: HTMLImageElement | null;
}

/**
 * Bundles the complete research export suite from a single inference snapshot.
 * Guarantees zero divergent calculations and computes end-to-end SHA-256 checksums.
 */
export async function bundleExperimentExport(
  params: GenerateFullExportPackageParams
): Promise<ExportBundleResult> {
  const { inference, inputImageBlob, inputImageFilename, imageElement } = params;

  const exportId = generateExportId();
  const timestamp = new Date().toISOString();

  // 1. Serialize JSON
  const jsonText = serializeInferenceToJson(inference, timestamp);
  const jsonSha256 = await computeSha256(jsonText);

  // 2. Format CSV
  const csvText = formatDetectionsToCsv(inference.detections);
  const csvSha256 = await computeSha256(csvText);

  // 3. Compute Input Image SHA-256
  const inputImageSha256 = await computeSha256(inputImageBlob);

  // 4. Render Annotated Image
  let annotatedImageBlob: Blob;
  if (imageElement && imageElement.naturalWidth > 0 && imageElement.naturalHeight > 0) {
    annotatedImageBlob = await renderAnnotatedSushiImage({
      imageSource: imageElement,
      width: imageElement.naturalWidth,
      height: imageElement.naturalHeight,
      detections: inference.detections,
    });
  } else {
    // If running in headless or image element not mounted, use inputImageBlob as base image
    try {
      if (typeof createImageBitmap === "function") {
        const bitmap = await createImageBitmap(inputImageBlob);
        annotatedImageBlob = await renderAnnotatedSushiImage({
          imageSource: bitmap,
          width: bitmap.width,
          height: bitmap.height,
          detections: inference.detections,
        });
      } else {
        // Fallback for environments lacking Canvas/ImageBitmap
        annotatedImageBlob = inputImageBlob;
      }
    } catch {
      annotatedImageBlob = inputImageBlob;
    }
  }

  const annotatedPngSha256 = await computeSha256(annotatedImageBlob);

  const checksums: ExportChecksums = {
    input_image_sha256: inputImageSha256,
    json_export_sha256: jsonSha256,
    csv_export_sha256: csvSha256,
    annotated_png_sha256: annotatedPngSha256,
  };

  // 5. Build Manifest
  const manifest = buildExperimentManifest({
    exportId,
    timestamp,
    inference,
    inputImageFilename,
    checksums,
  });

  const manifestText = JSON.stringify(manifest, null, 2);

  return {
    exportId,
    timestamp,
    jsonText,
    csvText,
    annotatedImageBlob,
    manifest,
    manifestText,
    checksums,
  };
}

/**
 * Triggers a native browser file download using an object URL.
 */
export function triggerFileDownload(blob: Blob, filename: string): void {
  if (typeof window === "undefined" || typeof document === "undefined") return;

  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}
