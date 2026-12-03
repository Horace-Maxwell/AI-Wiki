// node docs/assets/src/render-banner.mjs → docs/assets/banner-{light,dark}.png
import { chromium } from '@playwright/test';
import { readFileSync } from 'node:fs';
const html = readFileSync(new URL('./banner.html', import.meta.url), 'utf8');
const browser = await chromium.launch();
for (const theme of ['light', 'dark']) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 320 }, deviceScaleFactor: 2 });
  await page.setContent(html.replace('__THEME__', theme));
  await page.screenshot({ path: `docs/assets/banner-${theme}.png` });
}
await browser.close();
