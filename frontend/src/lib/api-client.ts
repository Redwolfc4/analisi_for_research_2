/**
 * Centralized API Client for Sushi AI
 * ====================================
 * Robust HTTP client with connection classification, AbortController timeout,
 * and comprehensive error messages.
 */

import {
  AnalysisParameters,
  HealthResponse,
  InferenceAnalyzeResponse,
  ModelInfoResponse,
  ApiClientOptions,
} from "@/types/api";

export type { ApiClientOptions };
import {
  MAX_FILE_SIZE_BYTES,
  MAX_FILE_SIZE_MB,
  isAllowedImageExtension,
} from "@/constants/limits";

const DEFAULT_API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8008/api/v1";

export class ApiError extends Error {
  public status?: number;
  public isNetworkError: boolean;
  public details?: unknown;

  constructor(
    message: string,
    options?: { status?: number; isNetworkError?: boolean; details?: unknown }
  ) {
    super(message);
    this.name = "ApiError";
    this.status = options?.status;
    this.isNetworkError = options?.isNetworkError ?? false;
    this.details = options?.details;
  }
}

export class SushiApiClient {
  private baseUrl: string;
  private defaultTimeoutMs: number;

  constructor(options?: ApiClientOptions) {
    this.baseUrl = options?.baseUrl || DEFAULT_API_BASE_URL;
    this.defaultTimeoutMs = options?.timeoutMs || 45000;
  }

  /**
   * Health check endpoint to verify backend status.
   */
  async checkHealth(signal?: AbortSignal): Promise<HealthResponse> {
    const url = `${this.baseUrl}/health`;
    return this.request<HealthResponse>(url, { signal });
  }

  /**
   * Fetch model and research metadata.
   */
  async getModelInfo(signal?: AbortSignal): Promise<ModelInfoResponse> {
    const url = `${this.baseUrl}/model/info`;
    return this.request<ModelInfoResponse>(url, { signal });
  }

  /**
   * Analyze sushi image using multi-stage detection and portion baseline.
   */
  async analyzeImage(
    file: File,
    params: AnalysisParameters,
    signal?: AbortSignal
  ): Promise<InferenceAnalyzeResponse> {
    // Validate file type
    if (!isAllowedImageExtension(file.name)) {
      const ext = file.name.split(".").pop()?.toLowerCase();
      throw new ApiError(
        `Format file tidak didukung: .${ext || "unknown"}. Gunakan JPG, PNG, atau WebP.`,
        { status: 400 }
      );
    }

    // Validate size (max limit from constants)
    if (file.size > MAX_FILE_SIZE_BYTES) {
      throw new ApiError(
        `Ukuran file terlalu besar (${(file.size / (1024 * 1024)).toFixed(1)} MB). Batas maksimum adalah ${MAX_FILE_SIZE_MB} MB.`,
        { status: 413 }
      );
    }

    const formData = new FormData();
    formData.append("image", file);
    formData.append("conf_thresh", params.confThresh.toString());
    formData.append("iou_thresh", params.iouThresh.toString());
    formData.append("containment_thresh", params.containmentThresh.toString());
    formData.append("baseline_method", params.baselineMethod);
    if (params.autoMode !== undefined) {
      formData.append("auto_mode", params.autoMode.toString());
    }

    const startTime = performance.now();
    const url = `${this.baseUrl}/inference/analyze`;
    const response = await this.request<InferenceAnalyzeResponse>(url, {
      method: "POST",
      body: formData,
      signal,
    });
    const endTime = performance.now();
    const httpDurationMs = Math.round((endTime - startTime) * 10) / 10;
    const inferenceTimeMs = response.image_metadata.inference_time_ms;
    const nonInferenceApproxMs = Math.max(
      0,
      Math.round((httpDurationMs - inferenceTimeMs) * 10) / 10
    );

    response.client_performance = {
      http_duration_ms: httpDurationMs,
      inference_time_ms: inferenceTimeMs,
      non_inference_request_time_approx_ms: nonInferenceApproxMs,
    };

    return response;
  }

  private async request<T>(url: string, init?: RequestInit): Promise<T> {
    const timeoutController = new AbortController();
    const timeout = setTimeout(() => {
      timeoutController.abort(new Error("Timeout"));
    }, this.defaultTimeoutMs);

    // Combine external signal and timeout
    let combinedSignal: AbortSignal = timeoutController.signal;
    if (init?.signal) {
      if (typeof AbortSignal.any === "function") {
        combinedSignal = AbortSignal.any([init.signal, timeoutController.signal]);
      } else {
        const customController = new AbortController();
        init.signal.addEventListener("abort", () => customController.abort());
        timeoutController.signal.addEventListener("abort", () => customController.abort());
        combinedSignal = customController.signal;
      }
    }

    try {
      const response = await fetch(url, {
        ...init,
        signal: combinedSignal,
      });

      clearTimeout(timeout);

      if (!response.ok) {
        let errorData: any = null;
        try {
          errorData = await response.json();
        } catch {
          // Non-JSON error body
        }

        const errorMessage =
          errorData?.detail ||
          errorData?.message ||
          `HTTP Error ${response.status}: ${response.statusText}`;

        throw new ApiError(errorMessage, {
          status: response.status,
          details: errorData,
        });
      }

      return (await response.json()) as T;
    } catch (err: unknown) {
      clearTimeout(timeout);

      if (err instanceof ApiError) {
        throw err;
      }

      // Check for user-initiated abort or timeout
      if (init?.signal?.aborted) {
        const abortErr = new Error("Permintaan dibatalkan oleh pengguna.");
        abortErr.name = "AbortError";
        throw abortErr;
      }

      if (timeoutController.signal.aborted) {
        throw new ApiError("Permintaan inferensi timed out setelah 45 detik.", {
          isNetworkError: true,
        });
      }

      // Network / connection error
      const originalMsg = (err as Error)?.message || "";
      throw new ApiError(
        `Gagal terhubung ke backend FastAPI (${this.baseUrl}): ${originalMsg}. Pastikan server backend sedang aktif.`,
        { isNetworkError: true }
      );
    }
  }
}

export const apiClient = new SushiApiClient();
