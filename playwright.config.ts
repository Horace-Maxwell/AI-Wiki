import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  workers: 2,
  timeout: 30000,
  outputDir: '/tmp/ai-wiki-playwright-results',
  reporter: 'list',
  use: {
    baseURL: 'http://127.0.0.1:4322',
    channel: process.env.CI ? undefined : 'chrome',
    viewport: { width: 1536, height: 1024 },
    screenshot: 'only-on-failure',
  },
  webServer: {
    command: 'python3 -m http.server 4322 --bind 127.0.0.1 --directory dist',
    url: 'http://127.0.0.1:4322/zh/',
    reuseExistingServer: !process.env.CI,
    timeout: 30000,
  },
});
