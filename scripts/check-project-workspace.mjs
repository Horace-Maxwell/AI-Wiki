// Run the actual website cells in the shipped WebAssembly Python. No external network.
import { chromium } from '@playwright/test';
import { readFileSync, readdirSync } from 'node:fs';
import assert from 'node:assert/strict';
const port = Number(process.env.AI_WIKI_READER_PORT ?? 4323);
if (!Number.isInteger(port) || port < 1024 || port > 65535) throw Error('Invalid preview port');
const base = 'http://127.0.0.1:' + port;
const projects = readdirSync('src/data/projects')
  .filter((n) => n.endsWith('.json'))
  .sort()
  .map((n) => JSON.parse(readFileSync('src/data/projects/' + n, 'utf8')));
const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
let runs = 0,
  traces = 0,
  solutions = 0;
const errors = [];
async function exercise(locale) {
  const page = await browser.newPage({
    reducedMotion: 'reduce',
    viewport: { width: locale === 'en' ? 1440 : 393, height: 930 },
  });
  page.setDefaultTimeout(30000);
  page.on('pageerror', (e) => errors.push(e.message));
  for (const p of projects) {
    const path = '/' + locale + '/projects/' + p.id + '/';
    try {
      const response = await page.goto(base + path, { waitUntil: 'load' });
      assert.equal(response.status(), 200);
      await page.locator('astro-island[ssr]:has(.pycell)').first().waitFor({ state: 'detached' });
      const cases = [
        ...p.steps.map((s, i) => ['s' + (i + 1), s]),
        ...p.yours.map((s, i) => ['r' + (i + 1), s]),
      ];
      for (const [id, item] of cases) {
        const cell = page.locator('[data-project-cell="' + id + '"]'),
          solution = id[0] === 'r';
        if (solution) await cell.locator('..').locator('..').locator('summary').first().click();
        const buttons = cell.locator('.pycell-bar button'),
          run = buttons.first(),
          trace = buttons.nth(1);
        await run.click();
        await cell
          .locator('.pycell-bar button:nth-child(2):enabled')
          .waitFor({ state: 'attached' });
        const actual = await cell.locator('.pycell-out pre').textContent();
        assert.equal(
          actual.trimEnd(),
          item.out[locale].join('\n').trimEnd(),
          path + id + ' printed a different result\n' + actual,
        );
        if (!solution) assert.equal(await cell.locator('[data-compare="match"]').count(), 1);
        runs++;
        if (solution) solutions++;
        await trace.click();
        await cell
          .locator('.pycell-bar button:nth-child(2):enabled')
          .waitFor({ state: 'attached' });
        assert.equal(
          await cell.locator('.step').count(),
          1,
          path + id + ' failed to trace ' + (await cell.locator('.pycell-out').innerText()),
        );
        assert.equal(await cell.locator('.is-error').count(), 0, path + id + ' trace has an error');
        traces++;
      }
      console.log(path, cases.length, 'runs and traces');
    } catch (error) {
      errors.push(path + ' ' + error.message.slice(0, 800));
      console.error(errors.at(-1));
    }
  }
  await page.close();
}
try {
  await Promise.all(['en', 'zh'].map(exercise));
} finally {
  await browser.close();
}
console.log({ projects: projects.length, runs, solutions, traces, errors: errors.length });
if (errors.length) process.exitCode = 1;
