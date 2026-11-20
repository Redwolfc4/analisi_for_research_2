import { describe, it, expect, vi, beforeEach } from "vitest";
import { SushiApiClient, ApiError } from "../src/lib/api-client";
import { AnalysisParameters } from "../src/types/api";

describe("SushiApiClient Contract & Validation", () => {
  let client: SushiApiClient;

  beforeEach(() => {
    client = new SushiApiClient({ baseUrl: "http://localhost:8008/api/v1" });
    vi.restoreAllMocks();
  });

  it("should reject unsupported file extensions with 400 Bad Request", async () => {
    const invalidFile = new File(["dummy content"], "sushi.gif", {
      type: "image/gif",
    });

    const params: AnalysisParameters = {
      confThresh: 0.25,
      iouThresh: 0.45,
      containmentThresh: 0.4,
      baselineMethod: "B2",
    };

    await expect(client.analyzeImage(invalidFile, params)).rejects.toThrow(
      "Format file tidak didukung: .gif"
    );
  });

  it("should reject files exceeding 15MB with 413 Payload Too Large", async () => {
    // 16 MB dummy file
    const largeContent = new Uint8Array(16 * 1024 * 1024);
    const largeFile = new File([largeContent], "large_sushi.jpg", {
      type: "image/jpeg",
    });

    const params: AnalysisParameters = {
      confThresh: 0.25,
      iouThresh: 0.45,
      containmentThresh: 0.4,
      baselineMethod: "B2",
    };

    await expect(client.analyzeImage(largeFile, params)).rejects.toThrow(
      "Ukuran file terlalu besar"
    );
  });

  it("should classify fetch network failure as network error", async () => {
    const validFile = new File(["dummy image"], "sushi.jpg", {
      type: "image/jpeg",
    });

    const params: AnalysisParameters = {
      confThresh: 0.25,
      iouThresh: 0.45,
      containmentThresh: 0.4,
      baselineMethod: "B2",
    };

    global.fetch = vi.fn().mockRejectedValue(new Error("Failed to fetch"));

    try {
      await client.analyzeImage(validFile, params);
      expect.unreachable();
    } catch (err) {
      expect(err).toBeInstanceOf(ApiError);
      expect((err as ApiError).isNetworkError).toBe(true);
      expect((err as ApiError).message).toContain("Gagal terhubung ke backend FastAPI");
    }
  });

  it("should parse HTTP error response properly from backend", async () => {
    const validFile = new File(["dummy image"], "sushi.jpg", {
      type: "image/jpeg",
    });

    const params: AnalysisParameters = {
      confThresh: 0.25,
      iouThresh: 0.45,
      containmentThresh: 0.4,
      baselineMethod: "B2",
    };

    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 422,
      statusText: "Unprocessable Content",
      json: async () => ({
        detail: "File gambar rusak atau tidak dapat didekode oleh OpenCV.",
      }),
    });

    try {
      await client.analyzeImage(validFile, params);
      expect.unreachable();
    } catch (err) {
      expect(err).toBeInstanceOf(ApiError);
      expect((err as ApiError).status).toBe(422);
      expect((err as ApiError).message).toContain(
        "File gambar rusak atau tidak dapat didekode oleh OpenCV."
      );
    }
  });
});

