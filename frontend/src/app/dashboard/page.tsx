"use client";

import React, { useState, useEffect } from "react";
import { useSushiInference } from "@/hooks/useSushiInference";
import { apiClient } from "@/lib/api-client";
import { HealthResponse, ModelInfoResponse } from "@/types/api";
import { Header } from "@/components/layout/Header";
import { Sidebar } from "@/components/layout/Sidebar";
import { useStudioStore } from "@/stores/useStudioStore";
import { useStudioStore } from "@/stores/useStudioStore";
import { DashboardView } from "@/views/DashboardView";
import { AnalysisView } from "@/views/AnalysisView";
import { TrainDataView } from "@/views/TrainDataView";
import { PanelLeft } from "lucide-react";

export default function DashboardStudioPage() {
  const {
    isLoading,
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
  } = useSushiInference();

  // Global UI Store (Zustand)
  const activeTab = useStudioStore((s) => s.activeTab);
  const setActiveTab = useStudioStore((s) => s.setActiveTab);
  const isSidebarCollapsed = useStudioStore((s) => s.isSidebarCollapsed);
  const toggleSidebarCollapse = useStudioStore((s) => s.toggleSidebarCollapse);
  const isMobileSidebarOpen = useStudioStore((s) => s.isMobileSidebarOpen);
  const setMobileSidebarOpen = useStudioStore((s) => s.setMobileSidebarOpen);
  const isExportDialogOpen = useStudioStore((s) => s.isExportDialogOpen);
  const setIsExportDialogOpen = useStudioStore((s) => s.setIsExportDialogOpen);

  const [backendHealth, setBackendHealth] = useState<HealthResponse | null>(null);
  const [modelInfo, setModelInfo] = useState<ModelInfoResponse | null>(null);
  const [isHealthChecking, setIsHealthChecking] = useState(false);
  const [isAnalyzingSample, setIsAnalyzingSample] = useState(false);

  // Poll backend health & model info
  useEffect(() => {
    let isMounted = true;
    const initBackend = async () => {
      setIsHealthChecking(true);
      try {
        const [health, info] = await Promise.allSettled([
          apiClient.checkHealth(),
          apiClient.getModelInfo(),
        ]);

        if (isMounted) {
          if (health.status === "fulfilled") setBackendHealth(health.value);
          if (info.status === "fulfilled") setModelInfo(info.value);
        }
      } catch {
        if (isMounted) {
          setBackendHealth(null);
          setModelInfo(null);
        }
      } finally {
        if (isMounted) setIsHealthChecking(false);
      }
    };

    initBackend();
    return () => {
      isMounted = false;
    };
  }, []);

  const handleSelectSample = async (sampleUrl: string, sampleFilename: string) => {
    setIsAnalyzingSample(true);
    try {
      const response = await fetch(sampleUrl);
      if (!response.ok) {
        throw new Error("Gagal mengambil file sampel sushi.");
      }
      const blob = await response.blob();
      const file = new File([blob], sampleFilename, { type: "image/jpeg" });
      setFile(file);
      setActiveTab("analysis");
    } catch (err) {
      console.error("Gagal memuat sampel:", err);
    } finally {
      setIsAnalyzingSample(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#060913] text-slate-800 dark:text-slate-100 transition-colors font-sans antialiased">
      {/* Studio Header with Active Tab Breadcrumb & Quick Actions */}
      <Header
        backendHealth={backendHealth}
        isHealthChecking={isHealthChecking}
        activeTabTitle={
          activeTab === "analysis"
            ? "Analisis Inferensi"
            : activeTab === "dashboard"
            ? "Ringkasan Eksekutif"
            : "Database Resep & Validasi"
        }
        onOpenExportDialog={() => setIsExportDialogOpen(true)}
        canExport={Boolean(result)}
        onToggleSidebar={() => setMobileSidebarOpen(!isMobileSidebarOpen)}
        isSidebarOpen={isMobileSidebarOpen}
      />

      {/* Internal Studio Workspace with Collapsible Sidebar */}
      <div className="relative w-full">
        <Sidebar
          activeTab={activeTab}
          onSelectTab={setActiveTab}
          isOpen={isMobileSidebarOpen}
          onCloseMobile={() => setMobileSidebarOpen(false)}
          isCollapsed={isSidebarCollapsed}
          onToggleCollapse={toggleSidebarCollapse}
          hasActiveInference={Boolean(result)}
        />

        {/* Mobile Floating Studio Navigation Trigger */}
        {!isMobileSidebarOpen && (
          <button
            onClick={() => setMobileSidebarOpen(true)}
            className="lg:hidden fixed bottom-6 left-4 z-30 flex items-center gap-2 px-3.5 py-2.5 rounded-full bg-[#E15B46] text-white shadow-lg shadow-orange-500/25 active:scale-95 transition-all text-xs font-semibold"
            aria-label="Buka navigasi studio"
          >
            <PanelLeft className="w-4 h-4" />
            <span>Menu Studio</span>
          </button>
        )}

        <main
          className={`min-h-[calc(100vh-5rem)] transition-[padding] duration-300 ease-[cubic-bezier(0.2,0,0,1)] w-full min-w-0 ${
            isSidebarCollapsed ? "lg:pl-20" : "lg:pl-64"
          }`}
        >
          <div className="w-full px-4 sm:px-6 lg:px-8 py-6 space-y-6">
            {activeTab === "dashboard" && (
              <DashboardView
                onSelectSample={handleSelectSample}
                onNavigateToAnalysis={() => setActiveTab("analysis")}
                isAnalyzingSample={isAnalyzingSample}
                backendHealth={backendHealth}
                modelInfo={modelInfo}
              />
            )}

            {activeTab === "analysis" && (
              <AnalysisView
                isLoading={isLoading}
                selectedFile={selectedFile}
                previewUrl={previewUrl}
                parameters={parameters}
                result={result}
                error={error}
                selectedDetectionId={selectedDetectionId}
                hoveredDetectionId={hoveredDetectionId}
                selectedClassFilter={selectedClassFilter}
                backendHealth={backendHealth}
                modelInfo={modelInfo}
                isExportDialogOpen={isExportDialogOpen}
                setIsExportDialogOpen={setIsExportDialogOpen}
                setFile={setFile}
                updateParameters={updateParameters}
                runAnalysis={runAnalysis}
                reset={reset}
                setSelectedDetectionId={setSelectedDetectionId}
                setHoveredDetectionId={setHoveredDetectionId}
                setSelectedClassFilter={setSelectedClassFilter}
              />
            )}

            {activeTab === "train-data" && <TrainDataView />}
          </div>
        </main>
      </div>
    </div>
  );
}

