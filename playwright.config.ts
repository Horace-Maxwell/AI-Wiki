import { defineConfig } from '@playwright/test';
const port = Number(process.env.AI_WIKI_E2E_PORT ?? '4322');
if (!Number.isInteger(port) || port < 1024 || port > 65535) {
  throw new Error('AI_WIKI_E2E_PORT must be an integer from 1024 to 65535');
}
const baseURL = `http://127.0.0.1:${port}`;
export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  workers: 2,
  // Article tests take 20–26 s on GitHub's Linux runners, close to 30 s; allow more time there only.
  timeout: process.env.CI ? 90000 : 30000,
  outputDir: '/tmp/ai-wiki-playwright-results',
  reporter: 'list',
  use: {
    baseURL,
    channel: process.env.CI ? undefined : 'chrome',
    viewport: { width: 1536, height: 1024 },
    screenshot: 'only-on-failure',
  },
  webServer: {
    command: `python3 -m http.server ${port} --bind 127.0.0.1 --directory dist`,
    url: `${baseURL}/zh/`,
    reuseExistingServer: false,
    timeout: 30000,
  },
});
