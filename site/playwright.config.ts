import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "tests/browser",
  workers: 1,
  timeout: 120000,
  use: {
    baseURL: "http://localhost:3171",
    channel: "chrome",
    colorScheme: "light",
  },
  webServer: {
    command: "npm run start -- -p 3171",
    url: "http://localhost:3171",
    reuseExistingServer: false,
    timeout: 90000,
  },
});
