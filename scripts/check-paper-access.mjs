/** Browser accessibility checks for both paper readers.
 * Install axe-core separately. Only a loopback site and local, previously
 * extracted guides are opened. No change to their content security policy.
 * See docs/DEVELOPMENT.md for the full and sample commands.
 */
import { readFileSync, realpathSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { resolve, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { chromium } from '@playwright/test';
import assert from 'node:assert/strict';

const file = process.argv[2];
assert(file && !file.startsWith('--'), 'Pass the local path to axe-core 4.14.1 axe.min.js');
const axe = realpathSync(file);
assert.equal(
  createHash('sha256').update(readFileSync(axe)).digest('hex'),
  '29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c',
  'Use the published axe-core@4.14.1 axe.min.js file',
);
const local = new URL(process.env.LOCAL_SITE || 'http://127.0.0.1:4386/');
assert(
  local.origin + '/' === local.href && local.hostname === '127.0.0.1' && local.protocol === 'http:',
);
const root = process.env.PAPER_EXTRACTED ? resolve(process.env.PAPER_EXTRACTED) : undefined;
const all = process.argv.includes('--all');
const home = 'shelf';
const ids = all
  ? JSON.parse(readFileSync('src/data/papers.json', 'utf8')).map((p) => p.id)
  : [
      'attention-all-you-need',
      'flashattention',
      'switch-transformers',
      'causal-diagrams-empirical-research',
      'efficient-memory-management-large-language',
      'outrageously-large-neural-networks',
    ];
if (all) assert.equal(new Set(ids).size, 200);
assert(ids.every((id) => /^[a-z0-9-]+$/.test(id)));
const browser = await chromium.launch();
const failures = [];
const pending = new Map();
let documents = 0,
  audits = 0,
  chartActions = 0;
try {
  for (const lang of ['en', 'zh']) {
    const page = await browser.newPage({ offline: !!root, reducedMotion: 'reduce' });
    page.setDefaultTimeout(25000);
    page.on('pageerror', (e) => failures.push([page.url(), e.message]));
    await page.route('**/*', (request) => {
      const url = request.request().url();
      if (!url.startsWith('http') || (!root && url.startsWith(local.href)))
        return request.continue();
      failures.push(['unexpected request', url]);
      return request.abort();
    });
    for (const [index, id] of [home, ...ids].entries()) {
      const shelf = id === home;
      const light = (index + (lang === 'en' ? 0 : 1)) % 2;
      await page.emulateMedia({ colorScheme: light ? 'light' : 'dark' });
      await page.setViewportSize({ width: light ? 1320 : 390, height: 900 });
      const disk = shelf ? (lang === 'en' ? 'index.html' : 'zh.html') : lang + '/' + id + '.html';
      const href = root
        ? pathToFileURL(join(root, disk)).href
        : local.href + lang + '/papers/' + (shelf ? '' : id + '/');
      if (root) assert(existsSync(join(root, disk)), disk);
      const response = await page.goto(href);
      assert(response?.ok(), href);
      documents++;
      if (!shelf) {
        await page.locator('[data-guess]:visible').first().waitFor();
        if (!root) {
          // The long-form calculation and chart hydrate when seen.
          for (const control of ['.read-knob input, .trace-dial input', '.proof-copy']) {
            const box = page.locator(control);
            await box.scrollIntoViewIfNeeded();
            await page
              .locator(
                control
                  .split(', ')
                  .map((s) => s + ':enabled')
                  .join(', '),
              )
              .waitFor();
          }
          await page.evaluate(() => window.scrollTo(0, 0));
        }
      }
      await page.evaluate(() => document.fonts.ready);
      // file: readers allow scripts from files but forbid inline sources.
      await page.addScriptTag(root ? { url: pathToFileURL(axe).href } : { path: axe });
      const check = async (stage) => {
        const result = await page.evaluate(async () => {
          await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
          const audit = await window.axe.run(document, {
            runOnly: {
              type: 'tag',
              values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa', 'best-practice'],
            },
            resultTypes: ['violations'],
          });
          return {
            pending: audit.incomplete.map((rule) => rule.id),
            issues: audit.violations.map((rule) => [
              rule.id,
              rule.impact,
              rule.nodes.length,
              rule.nodes.slice(0, 4).map((n) => [n.target, n.failureSummary]),
            ]),
          };
        });
        for (const rule of result.pending) pending.set(rule, (pending.get(rule) || 0) + 1);
        for (const issue of result.issues) failures.push([lang, id, stage, ...issue]);
        audits++;
        if (audits % 50 === 0 || result.issues.length)
          console.log(lang, id, stage, audits, 'audits', failures.length, 'issues');
      };
      await check('initial');
      if (shelf) continue;
      await page.locator('[data-guess]:visible').first().click();
      await page.evaluate(() => {
        for (const el of document.querySelectorAll(
          '.predict-steps, #paper-key, .row-work, .paper-trial, .trial-answer, .proof-questions details, #check details, #code details',
        ))
          if (el instanceof HTMLDetailsElement) el.open = true;
        document.querySelector('input[name=claim]')?.click();
        document.querySelector('[data-glyph]')?.click();
      });
      await check('expanded');
      await page.locator('[data-open-compare]').first().press('Enter');
      const modal = page.locator('#run-compare');
      await modal.waitFor();
      await modal.locator('[data-compare-step]').nth(1).press('Enter');
      await modal.locator('details').evaluateAll((list) => list.forEach((d) => (d.open = true)));
      await check('compare both runs');
      await modal.locator('[data-compare-close]').press('Enter');
      await modal.waitFor({ state: 'hidden' });
      if (!root) {
        const task = page.locator('#compare-task');
        if (await task.count()) {
          const before = await task.evaluate((node) => ({
            rows: [node.dataset.first, node.dataset.second],
            answer: node.querySelector('.trial-equation annotation')?.textContent,
            overflow: [...node.querySelectorAll('.trial-row')].filter(
              (row) => row.scrollWidth > row.clientWidth + 1,
            ).length,
          }));
          assert.equal(before.overflow, 0, href);
          assert.match(before.answer, /=-?\d+(\.\d+)?$/, href);
          await task.locator('.trial-load').click();
          await task.locator('.trial-load[data-current="true"]').waitFor();
          const state = await page.evaluate(() => ({
            rows: [...document.querySelectorAll('.comparison-controls select')].map(
              (el) => el.value,
            ),
            gap: document.querySelector('[data-gap-value]')?.dataset.gapValue,
            answer: document.querySelector('.trial-equation annotation')?.textContent,
          }));
          assert.deepEqual(state.rows, before.rows, href);
          const geometry = await page.evaluate(() => {
            const top = document.querySelector('.paper-nav').getBoundingClientRect().bottom;
            const input = document.querySelector('.comparison-controls select');
            const rect = input.getBoundingClientRect();
            const targets = [
              ...document.querySelectorAll(
                '.proof-bars [data-ref="true"], .proof-bars [aria-pressed="true"], .proof-compare, .proof-reason',
              ),
            ].map((el) => el.getBoundingClientRect());
            return {
              top,
              height: document.documentElement.clientHeight,
              focus:
                document.activeElement === input && rect.top >= top && rect.bottom <= innerHeight,
              count: targets.length,
              y0: Math.min(...targets.map((row) => row.top)),
              y1: Math.max(...targets.map((row) => row.bottom)),
            };
          });
          assert(geometry.focus, href + ' reference focus');
          assert.equal(geometry.count, 4, href);
          const { top, height, y0, y1 } = geometry;
          if (y1 - y0 <= height - top - 10)
            assert(y0 >= top && y1 <= height, href + ' visible pair ' + JSON.stringify(geometry));
          assert.equal(state.answer, before.answer, href);
          assert.equal(Number(state.gap), Number(before.answer.split('=')[1]), href);
          chartActions++;
        }
        await page.locator('.paper-math-open').click();
        await page.locator('#paper-math-dialog').waitFor();
        await check('equation');
        await page.locator('#paper-math-dialog [data-dismiss]').click();
        await page.locator('#paper-math-dialog').waitFor({ state: 'hidden' });
      }
    }
    await page.close();
  }
} finally {
  await browser.close();
}
if (all && !root) assert.equal(chartActions, 296);
console.log(root ? 'file' : 'site', {
  chartActions,
  documents,
  audits,
  issues: failures.length,
  manualReview: Object.fromEntries(pending),
});
if (failures.length) console.log(JSON.stringify(failures.slice(0, 12)));
assert.equal(failures.length, 0);
