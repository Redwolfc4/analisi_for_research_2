import path from "path";
import crypto from "crypto";
import fs from "fs";

const currentDir = path.resolve(__dirname);
export const PROJECT_ROOT = currentDir.includes("apps/web")
  ? path.resolve(__dirname, "../../../../")
  : path.resolve(__dirname, "../../../");
export const FIXTURES_DIR = path.resolve(__dirname, "../fixtures");

export const TEST_IMAGES = {
  GOLDEN_0344: path.resolve(
    PROJECT_ROOT,
    "extracted/sushi_dua_tahap/private11/test/images/private__WIN_20260701_13_58_36_Pro_0344_jpg.rf.08ad30a796eee349efa1308af0a97cae.jpg"
  ),
  MULTI_CLASS_0408: path.resolve(
    PROJECT_ROOT,
    "extracted/sushi_dua_tahap/private11/test/images/private__WIN_20260701_13_58_36_Pro_0408_jpg.rf.0426dd2e834fe7704f3ede4daeef1131.jpg"
  ),
  VALID_PNG: path.resolve(FIXTURES_DIR, "valid_sample.png"),
  EMPTY_NEGATIVE: path.resolve(FIXTURES_DIR, "empty_negative_plate.jpg"),
  INVALID_TXT: path.resolve(FIXTURES_DIR, "invalid_text.txt"),
  INVALID_PDF: path.resolve(FIXTURES_DIR, "invalid_document.pdf"),
  CORRUPT_JPG: path.resolve(FIXTURES_DIR, "corrupt_image.jpg"),
};

/**
 * Calculates SHA-256 hash of a Buffer or file.
 */
export function calculateSha256(data: Buffer | string): string {
  const hash = crypto.createHash("sha256");
  hash.update(data);
  return hash.digest("hex");
}

/**
 * Reads downloaded file from Playwright Download event and returns buffer and hash.
 */
export async function readDownloadArtifact(downloadPath: string): Promise<{ buffer: Buffer; sha256: string }> {
  const buffer = await fs.promises.readFile(downloadPath);
  const sha256 = calculateSha256(buffer);
  return { buffer, sha256 };
}

