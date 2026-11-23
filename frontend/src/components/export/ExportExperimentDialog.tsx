"use client";

import React, { useState } from "react";
import { ExportBundleResult } from "@/types/export";
import {
  bundleExperimentExport,
  triggerFileDownload,
} from "@/lib/export/export-manifest-builder";
import {
  Download,
  FileJson,
  FileSpreadsheet,
  FileImage,
  ShieldCheck,
  X,
  Loader2,
  CheckCircle2,
  Info,
} from "lucide-react";

import { ExportExperimentDialogProps } from "@/types";

export type { ExportExperimentDialogProps };

export const ExportExperimentDialog: React.FC<ExportExperimentDialogProps> = ({
  isOpen,
  onClose,
  inferenceResponse,
  inputImageBlob,
  inputImageFilename,
  imageElement,
}) => {
  const [bundle, setBundle] = useState<ExportBundleResult | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [downloadSuccessMessage, setDownloadSuccessMessage] = useState<string | null>(null);

  // Generate the export bundle when the dialog opens or dependencies change
  React.useEffect(() => {
    if (!isOpen) return;

    let isMounted = true;
    setIsGenerating(true);
    setBundle(null);
    setDownloadSuccessMessage(null);

    bundleExperimentExport({
      inference: inferenceResponse,
      inputImageBlob,
      inputImageFilename,
      imageElement,
    })
      .then((res) => {
        if (isMounted) {
          setBundle(res);
          setIsGenerating(false);
        }
      })
      .catch((err) => {
        console.error("Failed to generate export bundle:", err);
        if (isMounted) {
          setIsGenerating(false);
        }
      });

    return () => {
      isMounted = false;
    };
  }, [isOpen, inferenceResponse, inputImageBlob, inputImageFilename, imageElement]);

  if (!isOpen) return null;

  const handleDownloadJson = () => {
    if (!bundle) return;
    const blob = new Blob([bundle.jsonText], { type: "application/json" });
    triggerFileDownload(blob, bundle.manifest.artifacts.json_filename);
    setDownloadSuccessMessage("JSON analisis berhasil diunduh.");
  };

  const handleDownloadCsv = () => {
    if (!bundle) return;
    const blob = new Blob([bundle.csvText], { type: "text/csv;charset=utf-8;" });
    triggerFileDownload(blob, bundle.manifest.artifacts.csv_filename);
    setDownloadSuccessMessage("CSV deteksi berhasil diunduh.");
  };

  const handleDownloadPng = () => {
    if (!bundle) return;
    triggerFileDownload(bundle.annotatedImageBlob, bundle.manifest.artifacts.annotated_png_filename);
    setDownloadSuccessMessage("Citra anotasi resolusi asli berhasil diunduh.");
  };

  const handleDownloadManifest = () => {
    if (!bundle) return;
    const blob = new Blob([bundle.manifestText], { type: "application/json" });
    triggerFileDownload(blob, `${bundle.exportId}_manifest.json`);
    setDownloadSuccessMessage("Manifest kriptografis SHA-256 berhasil diunduh.");
  };

  const handleDownloadAll = () => {
    if (!bundle) return;
    handleDownloadJson();
    setTimeout(() => handleDownloadCsv(), 250);
    setTimeout(() => handleDownloadPng(), 500);
    setTimeout(() => handleDownloadManifest(), 750);
    setDownloadSuccessMessage("Seluruh paket laporan analisis sedang diunduh.");
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/60 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="relative w-full max-w-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-950/60">
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-sky-500/10 text-sky-600 dark:text-sky-400 border border-sky-500/20">
              <Download className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
                Ekspor Laporan Analisis Sushi AI
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Format terstandarisasi industri dengan verifikasi integritas hash SHA-256
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 text-slate-400 hover:text-slate-700 dark:hover:text-slate-100 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-lg transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 overflow-y-auto space-y-5 text-sm text-slate-600 dark:text-slate-300">
          {isGenerating ? (
            <div className="flex flex-col items-center justify-center py-12 space-y-3">
              <Loader2 className="w-8 h-8 text-[#E15B46] dark:text-sky-400 animate-spin" />
              <p className="text-xs font-mono text-slate-500 dark:text-slate-400">
                Menghitung checksum SHA-256 & merender citra resolusi asli...
              </p>
            </div>
          ) : bundle ? (
            <>
              {/* Snapshot Info Card */}
              <div className="bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-mono text-slate-500 dark:text-slate-400">Export Identifier:</span>
                  <span className="text-xs font-mono font-bold text-sky-700 dark:text-sky-400 bg-sky-100/80 dark:bg-sky-950/50 px-2 py-0.5 rounded border border-sky-200 dark:border-sky-800/50">
                    {bundle.exportId}
                  </span>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-2 border-t border-slate-200 dark:border-slate-800/80 text-xs font-mono">
                  <div>
                    <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Metode Baseline</span>
                    <span className="font-semibold text-slate-800 dark:text-slate-200">
                      {bundle.manifest.scientific_metadata.baseline_engine} (Deconstructed)
                    </span>
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Hidangan Aktif</span>
                    <span className="font-semibold text-slate-800 dark:text-slate-200">
                      {bundle.manifest.plate_summary.total_pieces_detected} Potong
                    </span>
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Total Bobot</span>
                    <span className="font-semibold text-slate-800 dark:text-slate-200">
                      {bundle.manifest.plate_summary.total_estimated_weight_g} g
                    </span>
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Estimasi Energi</span>
                    <span className="font-semibold text-emerald-600 dark:text-emerald-400">
                      {bundle.manifest.plate_summary.total_estimated_kcal} kcal
                    </span>
                  </div>
                </div>
              </div>

              {/* SHA-256 Checksums Table */}
              <div className="space-y-2">
                <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-800 dark:text-slate-200">
                  <ShieldCheck className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                  <span>Verifikasi Integritas Kriptografis (SHA-256)</span>
                </div>
                <div className="bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-slate-800 p-3 space-y-2 text-[11px] font-mono">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 border-b border-slate-200 dark:border-slate-800/60 pb-1.5">
                    <span className="text-slate-500 dark:text-slate-400">Input Image:</span>
                    <span className="text-slate-700 dark:text-slate-300 truncate max-w-[340px]" title={bundle.checksums.input_image_sha256}>
                      {bundle.checksums.input_image_sha256}
                    </span>
                  </div>
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 border-b border-slate-200 dark:border-slate-800/60 pb-1.5">
                    <span className="text-slate-500 dark:text-slate-400">Inference JSON:</span>
                    <span className="text-sky-700 dark:text-sky-300 truncate max-w-[340px]" title={bundle.checksums.json_export_sha256}>
                      {bundle.checksums.json_export_sha256}
                    </span>
                  </div>
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1 border-b border-slate-200 dark:border-slate-800/60 pb-1.5">
                    <span className="text-slate-500 dark:text-slate-400">Detections CSV:</span>
                    <span className="text-emerald-700 dark:text-emerald-300 truncate max-w-[340px]" title={bundle.checksums.csv_export_sha256}>
                      {bundle.checksums.csv_export_sha256}
                    </span>
                  </div>
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1">
                    <span className="text-slate-500 dark:text-slate-400">Annotated PNG:</span>
                    <span className="text-amber-700 dark:text-amber-300 truncate max-w-[340px]" title={bundle.checksums.annotated_png_sha256}>
                      {bundle.checksums.annotated_png_sha256}
                    </span>
                  </div>
                </div>
              </div>

              {/* Erratum Note */}
              <div className="flex items-start gap-2 bg-amber-50/70 dark:bg-slate-950/70 p-3 rounded-xl border border-amber-200/80 dark:border-slate-800 text-xs text-amber-900/90 dark:text-slate-400 leading-relaxed">
                <Info className="w-4 h-4 text-amber-600 dark:text-sky-400 shrink-0 mt-0.5" />
                <p>
                  <strong className="text-amber-900 dark:text-slate-200 font-semibold">Catatan Analisis Piring:</strong> Bobot shari piring uji 0344 adalah <strong>114.0 gram</strong> (3 potong <em>kappa_maki</em> @ 12g).
                </p>
              </div>

              {/* Success Notification */}
              {downloadSuccessMessage && (
                <div className="flex items-center gap-2 bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-800/50 text-emerald-800 dark:text-emerald-300 px-3 py-2 rounded-lg text-xs animate-in fade-in">
                  <CheckCircle2 className="w-4 h-4 shrink-0 text-emerald-600" />
                  <span>{downloadSuccessMessage}</span>
                </div>
              )}

              {/* Action Buttons */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 pt-2">
                <button
                  onClick={handleDownloadJson}
                  className="flex items-center justify-center gap-2 px-3 py-2.5 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 rounded-xl text-xs font-semibold border border-slate-200 dark:border-slate-700 transition-colors shadow-subtle dark:shadow-none"
                >
                  <FileJson className="w-4 h-4 text-sky-600 dark:text-sky-400" />
                  <span>Unduh JSON Analisis</span>
                </button>
                <button
                  onClick={handleDownloadCsv}
                  className="flex items-center justify-center gap-2 px-3 py-2.5 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 rounded-xl text-xs font-semibold border border-slate-200 dark:border-slate-700 transition-colors shadow-subtle dark:shadow-none"
                >
                  <FileSpreadsheet className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                  <span>Unduh CSV Deteksi</span>
                </button>
                <button
                  onClick={handleDownloadPng}
                  className="flex items-center justify-center gap-2 px-3 py-2.5 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 rounded-xl text-xs font-semibold border border-slate-200 dark:border-slate-700 transition-colors shadow-subtle dark:shadow-none"
                >
                  <FileImage className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                  <span>Unduh PNG Anotasi Asli</span>
                </button>
                <button
                  onClick={handleDownloadManifest}
                  className="flex items-center justify-center gap-2 px-3 py-2.5 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 rounded-xl text-xs font-semibold border border-slate-200 dark:border-slate-700 transition-colors shadow-subtle dark:shadow-none"
                >
                  <ShieldCheck className="w-4 h-4 text-purple-600 dark:text-purple-400" />
                  <span>Unduh Manifest JSON</span>
                </button>
              </div>
            </>
          ) : (
            <div className="text-center py-8 text-xs text-rose-500 dark:text-rose-400">
              Gagal memproses paket ekspor laporan analisis.
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between px-6 py-3.5 border-t border-slate-200 dark:border-slate-800 bg-slate-50/80 dark:bg-slate-950/60">
          <button
            onClick={onClose}
            className="px-4 py-2 text-xs font-medium text-slate-500 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 transition-colors"
          >
            Tutup
          </button>
          <button
            onClick={handleDownloadAll}
            disabled={!bundle || isGenerating}
            className="flex items-center gap-2 px-5 py-2 bg-[#E15B46] hover:bg-[#c94936] disabled:opacity-50 text-white rounded-xl text-xs font-semibold shadow-md shadow-orange-950/20 transition-colors"
          >
            <Download className="w-4 h-4" />
            <span>Unduh Seluruh Paket Laporan (4 Berkas)</span>
          </button>
        </div>
      </div>
    </div>
  );
};

