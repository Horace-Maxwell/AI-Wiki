import assert from 'node:assert/strict';
import { chromium, webkit, firefox } from '@playwright/test';
import { readFileSync } from 'node:fs';

const base = new URL(process.env.LOCAL_SITE || 'http://127.0.0.1:4386/');
assert(
  base.origin + '/' === base.href && base.hostname === '127.0.0.1' && base.protocol === 'http:',
);
const engine = process.env.ENGINE || 'chromium';
assert.ok(['chromium', 'webkit', 'firefox'].includes(engine));
const browser = await { chromium, webkit, firefox }[engine].launch({
  executablePath: process.env.PLAYWRIGHT_EXECUTABLE || undefined,
});
const all = process.argv.includes('--all');
const shared = process.argv.includes('--shared');
let pairs = 0,
  fits = 0,
  pan = 0;
const sample = [
  'attention-all-you-need',
  'outrageously-large-neural-networks',
  'efficient-memory-management-large-language',
  'switch-transformers',
  'maximum-likelihood-incomplete-data-em',
  ...(shared
    ? ['causal-diagrams-empirical-research', 'end-end-object-detection-transformers']
    : []),
];
const ids = all
  ? JSON.parse(readFileSync('src/data/papers.json', 'utf8')).map((c) => c.id)
  : sample;
const errors = [];
let runs = 0;
try {
  for (const locale of ['en', 'zh']) {
    const page = await browser.newPage({
      reducedMotion: 'reduce',
      colorScheme: locale === 'en' ? 'light' : 'dark',
    });
    await page.route('**/*', (route) =>
      route.request().url().startsWith(base.href) || !route.request().url().startsWith('http')
        ? route.continue()
        : route.abort(),
    );
    let id = '';
    page.on('pageerror', (e) => errors.push([locale, id, e.message]));
    page.setDefaultTimeout(30000);
    const settle = () =>
      page.evaluate(
        () =>
          new Promise((done) =>
            requestAnimationFrame(() =>
              requestAnimationFrame(() => requestAnimationFrame(() => done(null))),
            ),
          ),
      );
    for (const [i, name] of ids.entries()) {
      id = name;
      const small = i % 2 ? 390 : 320,
        big = i % 3 ? 1360 : 1024;
      const start = locale === 'zh' ? big : small;
      const end = locale === 'zh' ? small : big;
      await page.setViewportSize({ width: start, height: 890 });
      const url = base.href + locale + '/papers/' + id + '/';
      if (shared) {
        // A reader can follow the shared table without touching the screen.
        await page.setViewportSize({ width: 320, height: 900 });
        const response = await page.goto(url + '?rows=2-1#research');
        assert.equal(response?.status(), 200, id);
        await page.locator('.proof-plot select:enabled').first().waitFor({ timeout: 8000 });
        await page.evaluate(() => document.fonts.ready);
        await settle();
        const view = await page.locator('.proof-plot').evaluate((el) => {
          const title = el.querySelector('figcaption h3').getBoundingClientRect();
          const top = document.querySelector('.paper-nav').getBoundingClientRect().bottom;
          return {
            values: Array.from(el.querySelectorAll('select'), (s) => s.value).slice(0, 2),
            visible: title.top >= top - 1 && title.bottom <= innerHeight,
            overflow: document.documentElement.scrollWidth - innerWidth,
          };
        });
        if (!view.visible || view.overflow > 1 || view.values.join() !== '1,0')
          errors.push([locale, id, 'shared', view]);
        pairs++;
        await page.setViewportSize({ width: 390, height: 864 });
      } else {
        const res = await page.goto(url + '#paper-formula');
        assert.equal(res?.status(), 200, id);
      }
      const trigger = page.locator('.paper-math-open');
      const modal = page.locator('#paper-math-dialog');
      await trigger.waitFor();
      await page.evaluate(() => document.fonts.ready);
      const formula = await page.locator('#paper-display').elementHandle();
      const rect = () =>
        formula.evaluate((el) => {
          const r = el.getBoundingClientRect();
          const panel = el.closest('dialog');
          const size = Number.parseFloat(getComputedStyle(el).fontSize);
          return {
            modal: !!panel,
            top: r.top,
            bottom: r.bottom,
            belowNav: r.top - document.querySelector('.paper-nav').getBoundingClientRect().bottom,
            screenOverflow: document.documentElement.scrollWidth - innerWidth,
            over: panel ? panel.scrollWidth - panel.clientWidth : 0,
            height: r.height,
            maxHeight: innerHeight,
            focus: document.activeElement?.classList.contains('paper-math-open'),
            scroll: el.scrollWidth - el.clientWidth,
            size,
            count: document.querySelectorAll('#paper-display').length,
          };
        });
      const checkFit = async (phase) => {
        const d = await rect();
        if (!d.modal || d.over > 1 || d.size < 14 || (d.scroll > 1 && d.size > 14) || d.count !== 1)
          errors.push([locale, id, phase, d]);
        fits++;
        if (d.scroll > 1) pan++;
      };
      for (let j = 0; j < (all || shared ? 1 : 2); j++) {
        await trigger.press('Enter');
        await modal.waitFor();
        if (shared) {
          await page.evaluate(() => document.fonts.ready);
          await checkFit('initial');
          await modal.locator('.paper-math-body').evaluate((node) => {
            node.style.paddingInlineEnd = '35px';
          });
        } else {
          await page.setViewportSize({ width: j ? start : end, height: 820 });
          await page.evaluate(() => document.fonts.ready);
        }
        await settle();
        await checkFit(shared ? 'narrow' : 'fit');
        if ((i + j) % 2 === 0) await page.keyboard.press('Escape');
        else await modal.locator('[data-dismiss]').click();
        try {
          await modal.waitFor({ state: 'hidden', timeout: 5000 });
        } catch (cause) {
          const state = await modal.evaluate((el) => ({
            open: el.open,
            active: document.activeElement?.outerHTML.slice(0, 145),
            width: innerWidth,
            height: innerHeight,
            modal: el.matches(':modal'),
          }));
          throw Error(
            JSON.stringify({
              locale,
              id,
              j,
              dismiss: (i + j) % 2 ? 'click' : 'escape',
              state,
              errors,
            }),
            { cause },
          );
        }
        await settle();
        const out = await rect();
        if (
          out.modal ||
          out.belowNav < -1 ||
          out.top > out.maxHeight - 20 ||
          !out.focus ||
          out.count !== 1 ||
          out.screenOverflow > 1
        )
          errors.push([locale, id, 'restore', out]);
        runs++;
      }
      if (runs % 50 === 0) console.log(engine, runs, 'closed,', errors.length, 'issues');
    }
    await page.close();
  }
} finally {
  await browser.close();
}
console.log(engine, runs, 'verified,', errors.length, 'issues', { pairs, fits, pan });
assert.equal(fits, shared ? 2 * runs : runs);
if (shared) assert.equal(pairs, ids.length * 2);
if (errors.length) console.log(JSON.stringify(errors.slice(0, 15)));
assert.equal(errors.length, 0);
