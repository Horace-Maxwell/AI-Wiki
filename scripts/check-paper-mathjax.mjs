/** Optional renderer check for the distributed bilingual notebooks.
 * Usage: node scripts/check-paper-mathjax.mjs /path/to/mathjax/es5/tex-svg-full.js
 * Tested with mathjax@3.2.2, installed separately. No CDN or Jupyter connection.
 * Render the checked-in TeX only. Never evaluate arbitrary downloaded code. */
import { readFileSync, readdirSync } from 'node:fs';
import { resolve } from 'node:path';
import assert from 'node:assert/strict';
import { chromium } from '@playwright/test';
import katex from 'katex';

const library = process.argv[2];
if (!library) throw Error('Provide the local MathJax 3 tex-svg-full.js file');
const version = JSON.parse(readFileSync(resolve(library, '../../package.json'), 'utf8'));
assert.equal(version.name, 'mathjax');
assert.equal(version.version, '3.2.2');
const entries = [];
for (const locale of ['en', 'zh']) {
  const dir = 'dist/' + locale + '/examples/papers/';
  const paths = readdirSync(dir).filter((s) => s.endsWith('.ipynb'));
  assert.equal(paths.length, 200);
  for (const file of paths) {
    const book = JSON.parse(readFileSync(dir + file, 'utf8'));
    const before = entries.length;
    for (const cell of book.cells) {
      if (cell.cell_type !== 'markdown') continue;
      const blocks = [...cell.source.matchAll(/\$\$\n([\s\S]+?)\n\$\$/g)];
      assert.equal(blocks.length * 2, cell.source.split('$$').length - 1, file + ' ' + cell.id);
      for (const match of blocks) {
        const tex = match[1];
        katex.renderToString(tex, {
          output: 'mathml',
          displayMode: true,
          throwOnError: true,
          trust: false,
          strict: 'error',
        });
        entries.push({ file: locale + '/' + file, part: cell.id, tex });
      }
    }
    assert.ok(entries.length > before, file);
  }
}
const browser = await chromium.launch();
const network = [];
try {
  const context = await browser.newContext({ offline: true });
  const page = await context.newPage();
  await page.route('**/*', (route) => {
    network.push(route.request().url());
    return route.abort();
  });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.addScriptTag({
    content: 'window.MathJax = {startup:{typeset:false},svg:{fontCache:"none"}};',
  });
  await page.addScriptTag({ path: resolve(library) });
  await page.evaluate(() => Reflect.get(window, 'MathJax').startup.promise);
  for (let i = 0; i < entries.length; i += 120) {
    const bad = await page.evaluate(
      (group) => {
        const math = Reflect.get(window, 'MathJax');
        return group.flatMap(({ file, part, tex }) => {
          try {
            const node = math.tex2svg(tex, { display: true });
            const e = node.querySelector('[data-mml-node="merror"],[data-mjx-error],[fill="red"]');
            const box = node
              .querySelector('svg')
              ?.getAttribute('viewBox')
              ?.trim()
              .split(/\s+/)
              .map(Number);
            if (!e && box?.length === 4 && box.every(Number.isFinite) && box[2] > 0 && box[3] > 0)
              return [];
            return [
              {
                file,
                part,
                reason: e?.getAttribute('data-mjx-error') ?? e?.textContent ?? 'missing bounds',
                tex,
              },
            ];
          } catch (e) {
            return [{ file, part, reason: String(e), tex }];
          }
        });
      },
      entries.slice(i, i + 120),
    );
    errors.push(...bad);
  }
  console.log(
    'KaTeX and MathJax ' + version.version,
    entries.length,
    'display expressions in 400 notebooks',
    errors.length,
    'errors',
  );
  if (errors.length) console.log(errors.slice(0, 8));
  assert.deepEqual(network, []);
  assert.equal(errors.length, 0);
} finally {
  await browser.close();
}
