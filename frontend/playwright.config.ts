import { defineConfig, devices } from "@playwright/test";

/**
 * Playwright E2E Configuration for Sushi AI Studio
 * =================================================
 * Configured for deterministic, headless execution against local Next.js frontend (3000)
 * and FastAPI backend (8000).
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
    ["json", { outputFile: "test-results/playwright-results.json" }],
  ],
  outputDir: "test-results",
  use: {
    baseURL: process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3001",
    trace: "on-first-retry",
    screenshot: "only-on-failure",
    video: "retain-on-failure",
    acceptDownloads: true,
    actionTimeout: 15000,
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

