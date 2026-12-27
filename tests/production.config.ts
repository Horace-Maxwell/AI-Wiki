import { defineConfig } from '@playwright/test';

// Use new browser contexts, without a local server, stored cookies or credentials.
// Keep the destination explicit so a misspelled production URL cannot test localhost.
export default defineConfig({
  testDir: './e2e',
  testMatch: [
    'article-equations.spec.ts',
    'browser-programs.spec.ts',
    'checkpoints.spec.ts',
    'control-startup.spec.ts',
    'gradient-lab.spec.ts',
    'desk.spec.ts',
    'equation-stability.spec.ts',
    'experiments.spec.ts',
    'han-search.spec.ts',
    'notation.spec.ts',
    'reader-access.spec.ts',
    'reading-guide.spec.ts',
    'review.spec.ts',
    'site.spec.ts',
    'studio.spec.ts',
    'topic-map.spec.ts',
    'training-notebook.spec.ts',
    'transformer-flow.spec.ts',
    'visual-mechanisms.spec.ts',
    'paper-calculations.spec.ts',
    'research.spec.ts',
    'wiki.spec.ts',
  ],
  // Limit the shared historical suites to the flows affected by this release.
  grep: [
    /(?:article-equations|browser-programs|control-startup|gradient-lab|desk|equation-stability|experiments|han-search|notation|reader-access|reading-guide|site|studio|topic-map|training-notebook|transformer-flow|visual-mechanisms|research|paper-calculations)\.spec\.ts/,
    /a live TeX source updates|animation advances on request/,
    /home, article, formulas|full-text search and editorial|catalogue filters and timeline|lab sliders recompute and reset|mobile navigation fits|project assessment and versioned progress|English full text, empty searches/,
  ],
  timeout: 140000,
  expect: { timeout: 16000 },
  workers: 2,
  retries: 0,
  outputDir: '../.cache/production-tests',
  reporter: 'list',
  use: {
    baseURL: 'https://ai-wiki.horace-maxwell-dong.workers.dev',
    viewport: { width: 1536, height: 1024 },
    screenshot: 'only-on-failure',
    actionTimeout: 24000,
    navigationTimeout: 48000,
    acceptDownloads: true,
  },
});
