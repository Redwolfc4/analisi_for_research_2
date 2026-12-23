import { defineConfig, devices } from "@playwright/test";

/**
 * Playwright E2E Configuration for Sushi AI Studio
 * =================================================
 * Configured for deterministic, headless execution against local Next.js frontend (3000)
 * and FastAPI backend.
 */
export default defineConfig({
  testDir: "./tests/e2e",
  testMatch: "**/*.spec.ts",
  timeout: 45000,
  expect: {
    timeout: 10000,
  },
  fullyParallel: false,
  workers: 1, // Sequential execution for GPU inference stability
  forbidOnly: !!process.env.CI,
  retries: 0,
  reporter: [
    ["list"],
    ["html", { outputFolder: "playwright-report", open: "never" }],
    ["json", { outputFile: "test-output/playwright-results.json" }],
  ],
  // Playwright empties this folder first; test-results/ keeps the exports of earlier experiments.
  outputDir: "test-output",
  use: {
    baseURL: process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3001",
    trace: "on-first-retry",
    screenshot: "only-on-failure",
    video: process.env.PLAYWRIGHT_CHROMIUM_PATH ? "off" : "retain-on-failure",
    acceptDownloads: true,
    actionTimeout: 15000,
    // Set PLAYWRIGHT_CHROMIUM_PATH to use a browser that is already installed.
    launchOptions: { executablePath: process.env.PLAYWRIGHT_CHROMIUM_PATH || undefined },
  },
  projects: [
    {
      name: "chromium-desktop",
      use: {
        ...devices["Desktop Chrome"],
        viewport: { width: 1440, height: 900 },
      },
    },
    {
      name: "chromium-mobile",
      use: {
        ...devices["Pixel 5"],
        viewport: { width: 375, height: 812 },
      },
      testMatch: "**/responsive-a11y.spec.ts",
    },
    {
      name: "chromium-tablet",
      use: {
        viewport: { width: 768, height: 1024 },
      },
      testMatch: "**/responsive-a11y.spec.ts",
    },
  ],
});

