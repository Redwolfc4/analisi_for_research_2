/**
 * Upload Limits & Supported File Constants
 * ========================================
 */

import { AllowedImageExtension } from "@/types";

export const MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024; // 15 MB
export const MAX_FILE_SIZE_MB = 15;

export const ALLOWED_IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "webp"] as const;
export type { AllowedImageExtension };

export const ALLOWED_IMAGE_MIME_TYPES = [
  "image/jpeg",
  "image/png",
  "image/webp",
] as const;

export function isAllowedImageExtension(filename: string): boolean {
  const ext = filename.split(".").pop()?.toLowerCase();
  return ext ? (ALLOWED_IMAGE_EXTENSIONS as readonly string[]).includes(ext) : false;
}

