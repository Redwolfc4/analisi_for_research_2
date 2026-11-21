"use client";

import React, { useState, useRef, DragEvent, ChangeEvent } from "react";
import { Upload, Image as ImageIcon, X, AlertTriangle } from "lucide-react";
import { Button } from "@/components/ui/Button";
import {
  MAX_FILE_SIZE_BYTES,
  MAX_FILE_SIZE_MB,
  isAllowedImageExtension,
  ALLOWED_IMAGE_MIME_TYPES,
} from "@/constants/limits";

interface ImageDropzoneProps {
  selectedFile: File | null;
  previewUrl: string | null;
  onFileSelect: (file: File | null) => void;
  disabled?: boolean;
}

export const ImageDropzone: React.FC<ImageDropzoneProps> = ({
  selectedFile,
  previewUrl: _previewUrl,
  onFileSelect,
  disabled = false,
}) => {
  const [isDragOver, setIsDragOver] = useState(false);
  const [validationError, setValidationError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const validateAndSetFile = (file: File) => {
    setValidationError(null);

    const isMimeValid = (ALLOWED_IMAGE_MIME_TYPES as readonly string[]).includes(file.type);
    const isExtValid = isAllowedImageExtension(file.name);

    if (!isMimeValid && !isExtValid) {
      setValidationError("Format file tidak didukung. Harap unggah berkas format JPG, PNG, atau WebP.");
      return;
    }

    if (file.size > MAX_FILE_SIZE_BYTES) {
      setValidationError(
        `Ukuran file (${(file.size / (1024 * 1024)).toFixed(1)} MB) melebihi batas ${MAX_FILE_SIZE_MB} MB.`
      );
      return;
    }

    onFileSelect(file);
  };

  const handleDragOver = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    if (!disabled) setIsDragOver(true);
  };

  const handleDragLeave = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(false);
  };

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragOver(false);

    if (disabled) return;

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      validateAndSetFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileInputChange = (e: ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      validateAndSetFile(e.target.files[0]);
    }
  };

  const handleClear = () => {
    setValidationError(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
    onFileSelect(null);
  };

  return (
    <div className="space-y-2">
      <input
        ref={fileInputRef}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        className="hidden"
        onChange={handleFileInputChange}
        disabled={disabled}
      />

      {!selectedFile ? (
        <div
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          onClick={() => !disabled && fileInputRef.current?.click()}
          className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors ${
            isDragOver
              ? "border-sky-500 bg-sky-950/20"
              : "border-slate-800 hover:border-slate-700 bg-slate-900/50"
          } ${disabled ? "opacity-50 cursor-not-allowed" : ""}`}
        >
          <div className="flex flex-col items-center justify-center gap-2">
            <div className="w-10 h-10 rounded-full bg-slate-800 flex items-center justify-center text-slate-400">
              <Upload className="w-5 h-5 text-sky-400" />
            </div>
            <div>
              <p className="text-sm font-medium text-slate-200">
                Pilih atau seret gambar sushi ke sini
              </p>
              <p className="text-xs text-slate-500 mt-1">
                JPG, PNG, atau WebP (Maksimum 15 MB)
              </p>
            </div>
          </div>
        </div>
      ) : (
        <div className="flex items-center justify-between p-3 bg-slate-900 border border-slate-800 rounded-lg">
          <div className="flex items-center gap-3 overflow-hidden">
            <div className="w-8 h-8 rounded bg-slate-800 flex items-center justify-center shrink-0 text-sky-400">
              <ImageIcon className="w-4 h-4" />
            </div>
            <div className="min-w-0">
              <p className="text-xs font-medium text-slate-200 truncate">
                {selectedFile.name}
              </p>
              <p className="text-[11px] text-slate-500 font-mono">
                {(selectedFile.size / 1024).toFixed(1)} KB
              </p>
            </div>
          </div>
          <Button
            type="button"
            variant="ghost"
            size="sm"
            onClick={handleClear}
            disabled={disabled}
            className="text-slate-400 hover:text-rose-400"
          >
            <X className="w-4 h-4 mr-1" />
            Hapus
          </Button>
        </div>
      )}

      {validationError && (
        <div className="flex items-center gap-2 text-xs text-rose-400 bg-rose-950/40 p-2.5 rounded border border-rose-800/50">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{validationError}</span>
        </div>
      )}
    </div>
  );
};
