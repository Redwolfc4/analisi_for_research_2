"use client";

import { useState, useEffect, useCallback } from "react";
import { HealthResponse, ModelInfoResponse, BackendMetadataState } from "@/types";
import { apiClient } from "@/lib/api-client";

export type { BackendMetadataState };

/**
 * Custom Hook: useBackendMetadata
 * =================================
 * Centralizes polling and lifecycle management of FastAPI backend health
 * and machine learning model metadata.
 */
export function useBackendMetadata(): BackendMetadataState {
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [modelInfo, setModelInfo] = useState<ModelInfoResponse | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const fetchMetadata = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const [healthResult, modelResult] = await Promise.allSettled([
        apiClient.checkHealth(),
        apiClient.getModelInfo(),
      ]);

      if (healthResult.status === "fulfilled") {
        setHealth(healthResult.value);
      } else {
        setHealth(null);
        setError("Backend health check gagal dihubungi.");
      }

      if (modelResult.status === "fulfilled") {
        setModelInfo(modelResult.value);
      } else {
        setModelInfo(null);
      }
    } catch (err: unknown) {
      setHealth(null);
      setModelInfo(null);
      setError((err as Error)?.message || "Gagal menginisialisasi status server.");
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    let isMounted = true;

    fetchMetadata().catch(() => {
      if (isMounted) {
        setIsLoading(false);
      }
    });

    return () => {
      isMounted = false;
    };
  }, [fetchMetadata]);

  return {
    health,
    modelInfo,
    isLoading,
    isHealthy: health?.status === "healthy",
    error,
    refetch: fetchMetadata,
  };
}

