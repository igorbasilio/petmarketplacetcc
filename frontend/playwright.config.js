import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  workers: 1,
  timeout: 60000,
  expect: { timeout: 10000 },
  reporter: [["list"]],
  use: {
    baseURL: "http://localhost:5180",
    timezoneId: "America/Sao_Paulo",
    locale: "pt-BR",
    screenshot: "only-on-failure",
    trace: "retain-on-failure",
  },
  webServer: {
    command: "npm run dev -- --host 0.0.0.0 --port 5180 --strictPort",
    url: "http://localhost:5180",
    reuseExistingServer: false,
    env: { VITE_API_URL: "http://localhost:8010" },
  },
});
