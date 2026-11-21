"use client";

import { useState, useCallback, useEffect, useRef } from "react";
import {
  AnalysisParameters,
  InferenceAnalyzeResponse,
} from "@/types/api";
import { apiClient, ApiError } from "@/lib/api-client";
import { DEFAULT_ANALYSIS_PARAMETERS } from "@/constants/parameters";
import { useStudioStore } from "@/stores/useStudioStore";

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
  updateParameters: (params: Partial<AnalysisParameters>) => void;
  runAnalysis: () => Promise<void>;
  reset: () => void;
  setSelectedDetectionId: (id: number | null) => void;
  setHoveredDetectionId: (id: number | null) => void;
  setSelectedClassFilter: (cls: string) => void;
}

const DEFAULT_PARAMS = DEFAULT_ANALYSIS_PARAMETERS;

export function useSushiInference(): UseSushiInferenceReturn {
  const [status, setStatus] = useState<InferenceStateStatus>("idle");
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [parameters, setParameters] = useState<AnalysisParameters>(DEFAULT_PARAMS);
  const [result, setResult] = useState<InferenceAnalyzeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  // Global UI selection synchronized via Zustand
  const selectedDetectionId = useStudioStore((s) => s.selectedDetectionId);
  const hoveredDetectionId = useStudioStore((s) => s.hoveredDetectionId);
  const selectedClassFilter = useStudioStore((s) => s.selectedClassFilter);
  const setSelectedDetectionId = useStudioStore((s) => s.setSelectedDetectionId);
  const setHoveredDetectionId = useStudioStore((s) => s.setHoveredDetectionId);
  const setSelectedClassFilter = useStudioStore((s) => s.setSelectedClassFilter);
  const resetSelection = useStudioStore((s) => s.resetSelection);

  const abortControllerRef = useRef<AbortController | null>(null);

  // Object URL cleanup to prevent memory leaks
  useEffect(() => {
    if (!selectedFile) {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
        setPreviewUrl(null);
      }
      return;
    }

    const objectUrl = URL.createObjectURL(selectedFile);
    setPreviewUrl(objectUrl);

    return () => {
      URL.revokeObjectURL(objectUrl);
    };
  }, [selectedFile]);

  const setFile = useCallback((file: File | null) => {
    setSelectedFile(file);
    setResult(null);
    setError(null);
    resetSelection();
    setStatus(file ? "idle" : "idle");
  }, [resetSelection]);

  const updateParameters = useCallback(
    (newParams: Partial<AnalysisParameters>) => {
      setParameters((prev) => ({ ...prev, ...newParams }));
    },
    []
  );

  const reset = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    setSelectedFile(null);
    setResult(null);
    setError(null);
    resetSelection();
    setStatus("idle");
  }, [resetSelection]);

  const runAnalysis = useCallback(async () => {
    if (!selectedFile) {
      setError("Silakan pilih atau unggah gambar sushi terlebih dahulu.");
      return;
    }

    // Abort any ongoing request to prevent duplication
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }

    const controller = new AbortController();
    abortControllerRef.current = controller;

    setStatus("analyzing");
    setError(null);

    try {
      const response = await apiClient.analyzeImage(
        selectedFile,
        parameters,
        controller.signal
      );
      setResult(response);
      setStatus("success");
    } catch (err: unknown) {
      if ((err as Error)?.name === "AbortError") {
        setStatus("idle");
        return;
      }
      const msg =
        err instanceof ApiError
          ? err.message
          : "Terjadi kesalahan tidak terduga saat melakukan inferensi.";
      setError(msg);
      setStatus("error");
    } finally {
      if (abortControllerRef.current === controller) {
        abortControllerRef.current = null;
      }
    }
  }, [selectedFile, parameters]);

  return {
    status,
    isLoading: status === "analyzing" || status === "uploading",
    selectedFile,
    previewUrl,
    parameters,
    result,
    error,
    selectedDetectionId,
    hoveredDetectionId,
    selectedClassFilter,
    setFile,
    updateParameters,
    runAnalysis,
    reset,
    setSelectedDetectionId,
    setHoveredDetectionId,
    setSelectedClassFilter,
  };
}
