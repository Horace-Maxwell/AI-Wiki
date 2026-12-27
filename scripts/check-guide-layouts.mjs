/** Exercise the built reader in a real, isolated browser. Run after npm run build
 * with a local preview (see docs/DEVELOPMENT.md). Static coverage and numerical
 * correctness have separate tests. This check catches overflow, missing UI and
 * a chart that stops updating while a lesson control moves.
 */
import assert from 'node:assert/strict';
import { chromium, webkit, firefox } from '@playwright/test';
import { mkdirSync, writeFileSync, readdirSync, readFileSync } from 'node:fs';
import { lessonOrder } from '../src/data/lessons.ts';
import { variation } from '../src/lib/lesson-knobs.ts';
import { recallAlt } from '../src/lib/recall-alt.ts';
import { demos } from '../src/data/demos.ts';
import { labs } from '../src/data/labs.ts';
import { stages } from '../src/data/study.ts';
const opts = process.env;
const engine = opts.ENGINE || 'chromium';
const prefix = opts.RUN_NAME || 'walk-' + engine;
const d = '.cache/visual-checks/';
const root = new URL(opts.LOCAL_SITE || 'http://127.0.0.1:4386');
assert(
  ['127.0.0.1', 'localhost', '[::1]'].includes(root.hostname) &&
    root.protocol === 'http:' &&
    !root.username &&
    !root.password &&
    root.href === root.origin + '/',
  'LOCAL_SITE must be a loopback HTTP origin',
);
assert(/^[a-zA-Z0-9_-]+$/.test(prefix), 'Invalid RUN_NAME');
assert(['chromium', 'firefox', 'webkit'].includes(engine), 'Unknown ENGINE');
mkdirSync(d, { recursive: true });
const output = d + prefix + '.json';
const ids = (folder) =>
  readdirSync('dist/en/' + folder, { withFileTypes: true })
    .filter((f) => f.isDirectory() && f.name !== 'practice')
    .map((f) => f.name)
    .sort();
const routes = [
  '',
  'catalogue',
  'courses',
  'edition',
  'explainers',
  'graph',
  'history',
  'learn',
  'learn/practice',
  'learning',
  'papers',
  'paths',
  'projects',
  'sources',
  'visuals',
  'words',
];
const catalogue = readFileSync('src/data/catalogue.txt', 'utf8')
  .split(/^# /gm)
  .slice(1)
  .map((s) =>
    s
      .trim()
      .split('\n')
      .slice(1)
      .find((row) => row.trim() && !row.startsWith('#'))
      ?.split('|')[0]
      ?.trim(),
  );
assert.equal(catalogue.filter(Boolean).length, 24, 'Expected one example from each volume');
const pages = {
  learn: lessonOrder.map((o) => o.lesson.id),
  labs: labs.map((l) => l.id),
  study: stages.map((s) => s.id),
  explainers: demos.map((d) => d.id),
  projects: ids('projects'),
  wiki: [
    ...new Set([
      ...catalogue,
      'backpropagation',
      'transformer',
      'hopfield-networks',
      'quantization',
      'lecun',
      'ai-origins',
      'decision-trees',
      'attention',
      'causal-inference',
      'gradient-descent',
    ]),
  ],
  papers: [
    'attention-all-you-need',
    'pointnet',
    'highly-accurate-protein-structure-prediction',
    'computing-machinery-intelligence',
  ],
  route: routes,
};
if (process.argv.includes('--all')) {
  pages.wiki = ids('wiki');
  pages.papers = ids('papers');
  assert.equal(pages.wiki.length, 1000);
  assert.equal(pages.papers.length, 200);
}
const sizes = (opts.WIDTHS || '320,390,768,1024,1440').split(',').map(Number);
const kinds = (opts.KINDS || Object.keys(pages).join(',')).split(',');
const locales = (opts.LANGS || 'en,zh').split(',');
assert(locales.length && locales.every((l) => ['en', 'zh'].includes(l)), 'Invalid LANGS');
assert(
  sizes.every((width) => Number.isInteger(width) && width >= 280 && width <= 3840),
  'Invalid WIDTHS',
);
assert(
  kinds.every((k) => Object.hasOwn(pages, k)),
  'Invalid KINDS',
);
const only = opts.ONLY ? new RegExp(opts.ONLY) : undefined;
const expected =
  kinds.reduce((n, k) => n + pages[k].filter((id) => !only || only.test(id)).length, 0) *
  locales.length;
assert(expected > 0, 'No pages matched');
const b = await { chromium, firefox, webkit }[engine].launch({
  executablePath: opts.PLAYWRIGHT_EXECUTABLE || undefined,
});
const results = [],
  errors = [];
const failed = (r, msg) => {
  errors.push([r, msg]);
  console.log('issue', r, JSON.stringify(msg).slice(0, 245));
};
const save = () =>
  writeFileSync(output, JSON.stringify({ engine, expected, sizes, results, errors }));
const total = () =>
  console.log(
    'Pages',
    results.length,
    'states',
    results.reduce((a, b) => a + b.states, 0),
    'width checks',
    results.reduce((a, b) => a + b.widths, 0),
    'issues',
    errors.length,
  );
try {
  for (const locale of locales) {
    const p = await b.newPage({
      viewport: { width: sizes[0], height: 836 },
      reducedMotion: 'reduce',
      colorScheme: locale === 'en' ? 'light' : 'dark',
      serviceWorkers: 'block',
    });
    let route = '';
    p.on('pageerror', (e) => failed(route, 'JS ' + e.message.slice(0, 128)));
    p.on('console', (m) => {
      if (m.type() === 'error') failed(route, 'console ' + m.text().slice(0, 114));
    });
    p.setDefaultTimeout(20000);
    for (const family of kinds)
      for (const id of pages[family]) {
        if (only && !only.test(id)) continue;
        route =
          '/' +
          locale +
          '/' +
          (family === 'route' ? (id ? id + '/' : '') : family + '/' + id + '/');
        const item = { locale, family, id, states: 0, widths: 0 };
        const first = family === 'route' ? 'start' : family === 'papers' ? 'evidence' : 'example';
        try {
          const res = await p.goto(root.origin + route + '?walk=' + first, {
            waitUntil: 'domcontentloaded',
            timeout: 70000,
          });
          if (!res.ok()) throw Error('HTTP ' + res.status());
          const area = p.locator('.rg');
          const req = {
            learn: '.rg-trial .review-plot',
            labs: '.rg-table',
            study: '.rg-study-img svg',
            explainers: '.rg-scrub',
            projects: '.rg-code',
            papers: '.rg-example',
            wiki: '.rg-passage',
            route: '.rg-journey',
          };
          await area.locator(req[family]).first().waitFor();
          await p.evaluate(() => document.fonts.ready);
          const verify = async () => {
            const stats = await area.evaluate((e) => {
              const row = e.querySelector('.rg-body');
              const issues = [];
              if (e.querySelector('[role=alert],.rg-alert')) issues.push('alert panel');
              if (e.querySelector('.katex-error')) issues.push('TeX error');
              // Vocabulary and code legitimately discuss NaN and undefined. Check the rendered numbers.
              const bad = /\b(?:NaN|Infinity|undefined)\b/.exec(
                [
                  ...row.querySelectorAll(
                    'output,.rg-note,.rg-number,.rg-graph svg,.demo-stage,.rg-formula .live-tex,.rg-table td,.rg-readout',
                  ),
                ]
                  .map((a) => a.textContent)
                  .join(' '),
              );
              if (bad) issues.push('bad value ' + bad[0]);
              const fit = e.querySelectorAll(
                '.rg-top,.rg-bottom,.rg-actions,.rg-tabs,.rg-trace,.rg-options,.rg-body,.rg-pair,.rg-step-head,.rg-graph,.rg-table,.rg-check,.rg-work,.rg-study-img,.rg-example,.rg-passage,.rg-excerpt,.rg-ladder,.rg-trial,.rg-focus,.rg-hint,.rg-next,.demo-frames,.rg-caption,.rg-read-question,.rg-controls,.rg-graph .rg-value,.rg-nudge,.rg-solution,.rg-substitution,.rg-substitution .worked-math,.rg-journey,.rg-lead,.rg-start-grid,.rg-words,.rg-number,.rg-graph button,.rg-trial h3,.rg-readout,.rg-question',
              );
              for (const el of [e, ...fit])
                if (el.scrollWidth > el.clientWidth + 2)
                  issues.push([el.tagName, el.className, el.scrollWidth, el.clientWidth]);
              for (const v of e.querySelectorAll('.review-plot,.study-art,.rg-svg>svg')) {
                const a = v.getBoundingClientRect();
                for (const t of v.querySelectorAll('text')) {
                  if (
                    !t.textContent.trim() ||
                    getComputedStyle(t).visibility === 'hidden' ||
                    Number(getComputedStyle(t).opacity) === 0
                  )
                    continue;
                  const r = t.getBoundingClientRect();
                  if (
                    r.width &&
                    r.height &&
                    (r.left < a.left - 2 ||
                      r.right > a.right + 2 ||
                      r.top < a.top - 3 ||
                      r.bottom > a.bottom + 3)
                  )
                    issues.push([
                      t.textContent.slice(0, 28),
                      Math.round(r.left - a.left),
                      Math.round(r.right - a.right),
                      Math.round(r.top - a.top),
                      Math.round(r.bottom - a.bottom),
                    ]);
                }
              }
              return { width: innerWidth, issues: issues.slice(0, 8) };
            });
            if (stats.issues.length) failed(route, [item.states, stats]);
            item.widths++;
          };
          const settle = () =>
            p.evaluate(
              () =>
                new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r()))),
            );
          const adjust = async (sel, target) => {
            await area.locator(sel).fill(String(target));
            await settle();
          };
          if (family === 'learn') {
            const reference = variation(id, locale);
            await area.locator('.rg-calculation').click();
            const calculation = area.locator('.rg-substitution');
            await calculation.waitFor();
            for (let k = 0; k <= reference.last; k++) {
              const v = variation(id, locale, k);
              await adjust('#rg-slider', k);
              const actual = await area.locator('.rg-readout').textContent();
              const rendered = await calculation.locator('annotation, pre code').allTextContents();
              const lines =
                v.work.kind === 'math'
                  ? [v.work.rule, v.work.value].filter(Boolean)
                  : [v.work.code];
              if (JSON.stringify(rendered) !== JSON.stringify(lines))
                failed(route, ['substitution', k, rendered.map((line) => line.slice(0, 60))]);
              if (actual !== recallAlt(v.picture, locale, true) + '. ' + v.readout)
                failed(route, ['slider', k, actual.slice(-60)]);
              item.states++;
              await verify();
            }
          }
          if (family === 'explainers') {
            const end = demos.find((d) => d.id === id).end;
            for (let k = 0; k <= end; k++) {
              await adjust('.rg-scrub input', k);
              assert.equal(await area.locator('.rg-scrub input').inputValue(), String(k));
              assert((await area.locator('.rg-note').textContent()).trim());
              item.states++;
              await verify();
            }
          }
          if (['learn', 'study', 'wiki', 'projects', 'papers'].includes(family)) {
            const steps = await area.locator('.rg-ladder button').all();
            assert(steps.length > 0, 'No guided steps');
            for (const btn of steps) {
              await btn.click();
              await settle();
              assert.equal(await btn.getAttribute('aria-pressed'), 'true');
              if (family === 'projects' && (await area.locator('.rg-result summary').count()))
                await area.locator('.rg-result summary').click();
              if ((await area.locator('.rg-example p,.rg-excerpt p').count()) < 1)
                failed(route, 'missing step');
              item.states++;
              await verify();
            }
          }
          if (family === 'labs' || family === 'route') {
            item.states++;
            await verify();
          }
          for (const width of sizes) {
            await p.setViewportSize({ width, height: width < 768 ? 780 : 985 });
            await settle();
            await verify();
          }
          await p.setViewportSize({ width: sizes[0], height: 836 });
          await area.locator('[data-walk=check]').click();
          await area.locator('.rg-options button, .rg-check>.rg-secondary').first().click();
          await area.locator('.rg-explain').waitFor();
          item.states++;
          await verify();
          await area.locator('[data-walk=start]').click();
          await area.locator('.rg-lead').waitFor();
          for (const summary of await area
            .locator('.rg-start-grid details:not([open]) summary')
            .all())
            await summary.click();
          item.states++;
          await verify();
          if (family === 'papers' || family === 'wiki') {
            await area.locator('[data-walk=compare]').click();
            await area.locator('.rg-svg svg').nth(1).waitFor();
            await settle();
            item.states++;
            await verify();
            for (const other of (await area.locator('.rg-scenes button').all()).slice(1)) {
              await other.click();
              await area.locator('.rg-svg svg').nth(1).waitFor();
              await settle();
              item.states++;
              await verify();
            }
          }
        } catch (e) {
          failed(route, String(e).slice(0, 212));
        }
        results.push(item);
        if (results.length % 15 === 0) {
          save();
          total();
        }
      }
    await p.close();
  }
} finally {
  save();
  total();
  await b.close();
}
assert.equal(results.length, expected);
if (errors.length) process.exitCode = 1;
