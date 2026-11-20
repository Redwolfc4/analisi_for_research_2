"use client";

import React, { useState, useEffect } from "react";
import { useSushiInference } from "@/hooks/useSushiInference";
import { apiClient } from "@/lib/api-client";
import { HealthResponse, ModelInfoResponse } from "@/types/api";
import { Header } from "@/components/layout/Header";
import { Sidebar, StudioTab } from "@/components/layout/Sidebar";
import { DashboardView } from "@/views/DashboardView";
import { AnalysisView } from "@/views/AnalysisView";
import { TrainDataView } from "@/views/TrainDataView";

export default function SushiAiStudioPage() {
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

  const [activeTab, setActiveTab] = useState<StudioTab>("analysis");
  const [isSidebarCollapsed, setIsSidebarCollapsed] = useState(false);
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState(false);

  const [backendHealth, setBackendHealth] = useState<HealthResponse | null>(null);
  const [modelInfo, setModelInfo] = useState<ModelInfoResponse | null>(null);
  const [isHealthChecking, setIsHealthChecking] = useState(false);
  const [isExportDialogOpen, setIsExportDialogOpen] = useState(false);
  const [isAnalyzingSample, setIsAnalyzingSample] = useState(false);

  // Poll backend health & model info on initial load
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

  // One-click sample loading from Dashboard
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

  const getTabTitle = (tab: StudioTab): string => {
    switch (tab) {
      case "dashboard":
        return "Dashboard";
      case "analysis":
        return "Analysis Studio";
      case "train-data":
        return "Train Data & Resep";
      default:
        return "Studio";
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-[#0b0f19] text-slate-800 dark:text-slate-100 transition-colors font-sans antialiased">
      {/* Top Header */}
      <Header
        backendHealth={backendHealth}
        isHealthChecking={isHealthChecking}
        onOpenExportDialog={() => setIsExportDialogOpen(true)}
        canExport={Boolean(result && selectedFile)}
        activeTabTitle={getTabTitle(activeTab)}
        onToggleSidebar={() => setIsMobileSidebarOpen((prev) => !prev)}
      />

      {/* Collapsible Left Sidebar */}
      <Sidebar
        activeTab={activeTab}
        onSelectTab={setActiveTab}
        isOpen={isMobileSidebarOpen}
        onCloseMobile={() => setIsMobileSidebarOpen(false)}
        isCollapsed={isSidebarCollapsed}
        onToggleCollapse={() => setIsSidebarCollapsed((prev) => !prev)}
        hasActiveInference={Boolean(result)}
      />

      {/* Main Content Area */}
      <main
        className={`transition-all duration-300 ${
          isSidebarCollapsed ? "lg:pl-20" : "lg:pl-64"
        }`}
      >
        <div className="max-w-7xl mx-auto p-4 sm:p-6 lg:p-8">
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
  );
}
