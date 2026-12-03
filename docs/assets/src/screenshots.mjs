// Re-render README screenshots from a built site: `npm run build`, then
// `node docs/assets/src/screenshots.mjs` (serves dist/ on a spare port).
import { chromium } from '@playwright/test';
import { spawn } from 'node:child_process';
import { setTimeout as wait } from 'node:timers/promises';

const port = 4351;
const server = spawn('python3', ['-m', 'http.server', String(port), '--bind', '127.0.0.1', '--directory', 'dist'], { stdio: 'ignore' });
await wait(1500);
const shots = [
  ['home-en', '/en/'], ['home-zh', '/zh/'],
  ['article-en', '/en/wiki/nash-equilibrium/'], ['article-zh', '/zh/wiki/nash-equilibrium/'],
];
const browser = await chromium.launch();
try {
  for (const scheme of ['light']) {
    const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, colorScheme: scheme });
    for (const [name, path] of shots) {
      await page.goto(`http://127.0.0.1:${port}${path}`, { waitUntil: 'networkidle' });
      await page.screenshot({ path: `docs/assets/${name}.png` });
    }
  }
} finally {
  await browser.close();
  server.kill();
}
