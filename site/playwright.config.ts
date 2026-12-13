import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "tests/browser",
  workers: 1,
  timeout: 120000,
  use: {
    baseURL: "http://localhost:3171",
    ...(process.env.CI ? {} : { channel: "chrome" }),
    colorScheme: "light",
  },
  webServer: {
    command:
      "npx tsx --env-file-if-exists=.env scripts/reset-e2e.ts && npm run start -- -p 3171",
    url: "http://localhost:3171",
    reuseExistingServer: false,
    timeout: 90000,
    env: {
      ...process.env,
      GUEST_DAILY_AI_LIMIT: "2",
      OPENAI_API_KEY: "",
      TURNSTILE_SITE_KEY: "",
      TURNSTILE_SECRET_KEY: "",
    },
  },
});
