/** Check every display in the final HTML, lesson walkthroughs, settings and small examples. Detached
 * KaTeX output only. No lesson, script, user input or network request runs.
 * Usage: node --import tsx scripts/check-notation.mjs [dist] */
import { drawNotation } from '../src/lib/notation-drawings.ts';
import { fromHtml } from 'hast-util-from-html';
import { chromium } from '@playwright/test';
import { stripTypeScriptTypes } from 'node:module';
import { readFileSync, globSync } from 'node:fs';
import { join } from 'node:path';
import { strict as assert } from 'node:assert';
import { renderToString } from 'katex';
import { symbols } from '../src/data/notation-examples.ts';
import { lessonTraces } from '../src/data/lesson-traces.ts';
import { variation } from '../src/lib/lesson-knobs.ts';
import { notation } from '../src/lib/notation.ts';
const root = process.argv[2] || 'dist';
const paint = stripTypeScriptTypes(readFileSync('src/lib/notation-mark.ts', 'utf8'));
const rows = new Map();
const counts = { en: {}, zh: {} };
for (const file of globSync(join(root, '{en,zh}/**/index.html')).sort()) {
  const [lang, family, id] = file.slice(join(root, '/').length).split('/');
  const zone = ['wiki', 'learn', 'papers', 'graph'].includes(family);
  if (!zone) {
    assert(!readFileSync(file, 'utf8').includes('class="katex-display"'), file);
    continue;
  }
  const count = (counts[lang][family] ??= { pages: 0, withSigns: 0, formulas: 0, explained: 0 });
  const html = readFileSync(file, 'utf8');
  let covered = false;
  for (const line of html.split('class="katex-display"').slice(1)) {
    const match = /<annotation encoding="application\/x-tex">([^<]+)<\/annotation>/.exec(line);
    assert(match, file);
    const tex = fromHtml(match[1], { fragment: true }).children[0]?.value;
    assert(tex, file);
    const keys = notation(tex);
    count.formulas++;
    if (!keys.length) {
      console.error('No symbol match', file, tex.slice(0, 128));
      process.exitCode = 1;
      continue;
    }
    covered = true;
    count.explained++;
    if (!rows.has(tex)) rows.set(tex, { keys, source: id });
  }
  count.pages++;
  if (covered) count.withSigns++;
}
assert.equal(counts.en.wiki.pages, 1000);
assert.equal(counts.en.wiki.formulas, counts.zh.wiki.formulas);
assert.deepEqual(counts.en, counts.zh);
assert.equal(counts.en.papers.formulas, 21);
assert.equal(counts.en.graph.formulas, 1);
const examples = Object.entries(symbols).flatMap(([key, x]) =>
  x.cases.map((tex) => [tex, { keys: notation(tex), source: 'sample-' + key }]),
);
// A MathLine can span two separate KaTeX trees. Use exactly the same
// combined operator set as MathLine, retaining each tree's own MathML.
const lessons = [];
for (const [id, trace] of Object.entries(lessonTraces)) {
  function add(label, lines) {
    const tex = lines.join(' ');
    const keys = notation(tex);
    lessons.push([tex, { keys, source: id + '-' + label, lines }]);
  }
  trace.steps.forEach((step, i) => {
    if (step.math) add('step-' + i, [step.math]);
  });
  const last = variation(id, 'en').last;
  for (let i = 0; i <= last; i++) {
    const { work } = variation(id, 'en', i);
    if (work.kind === 'math') add('dial-' + i, [work.rule, work.value].filter(Boolean));
  }
}
const inputs = [...rows, ...examples, ...lessons];
const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
try {
  const page = await browser.newPage({ serviceWorkers: 'block' });
  await page.route('**/*', (r) => r.abort());
  await page.setContent('<main></main>');
  await page.addScriptTag({ type: 'module', content: paint + '\nwindow.checkSign=markSign;' });
  await page.waitForFunction(() => typeof window.checkSign === 'function');
  const graphics = stripTypeScriptTypes(readFileSync('src/lib/notation-svg.ts', 'utf8'));
  await page.addScriptTag({
    type: 'module',
    content: graphics + '\nwindow.illustrate=drawSketch;',
  });
  await page.waitForFunction(() => typeof window.illustrate === 'function');
  const css = readFileSync('src/styles/read-symbols.css', 'utf8');
  await page.addStyleTag({
    content:
      '*{box-sizing:border-box} :root{--body:Arial,sans-serif;--ink:#172445;--muted:#4a576f;--blue-strong:#0047d8;--blue-soft:#eaf3ff;--paper:#fff;--raised:#fff;}' +
      css,
  });
  const states = Object.keys(symbols).flatMap((key) =>
    ['en', 'zh'].flatMap((lang) =>
      [false, true].map((b) => ({ key, lang, b, sketch: drawNotation(key, lang, b) })),
    ),
  );
  const problems = await page.evaluate((states) => {
    const issues = [];
    const body = document.querySelector('main');
    for (const width of [175, 258, 604]) {
      const group = states.map(({ lang, sketch }) => {
        const root = document.createElement('section');
        root.className = 'math-read';
        root.lang = lang;
        root.style.width = width + 'px';
        root.innerHTML =
          '<div class="mr-panel" style="padding:0"><div class="mr-sketch"></div></div>';
        root.querySelector('.mr-sketch').append(window.illustrate(sketch));
        body.append(root);
        return root;
      });
      group.forEach((r, n) => {
        const { key, lang, b } = states[n];
        const svg = r.querySelector('svg');
        const v = svg.getBoundingClientRect();
        const labels = [...svg.querySelectorAll('text')].map((node) => [
          node.textContent,
          node.getBoundingClientRect(),
        ]);
        const issue = (...reason) => issues.push({ key, lang, b, width, reason });
        if (
          !labels.length ||
          !v.width ||
          !v.height ||
          v.width > width + 1 ||
          r.scrollWidth > r.clientWidth + 1
        )
          issue('layout', r.scrollWidth, r.clientWidth);
        for (const [i, [s, a]] of labels.entries()) {
          if (
            a.left < v.left - 2 ||
            a.top < v.top - 2 ||
            a.right > v.right + 2 ||
            a.bottom > v.bottom + 2
          )
            issue('label outside', s);
          for (const [other, c] of labels.slice(i + 1)) {
            if (
              Math.min(a.right, c.right) - Math.max(a.left, c.left) > 1.5 &&
              Math.min(a.bottom, c.bottom) - Math.max(a.top, c.top) > 1.5
            )
              issue('overlap', s, other);
          }
        }
      });
      body.replaceChildren();
    }
    return issues;
  }, states);
  console.log(
    'Symbol drawing states',
    states.length,
    'at three widths. Layout risks',
    problems.length,
  );
  if (problems.length) {
    console.error(JSON.stringify(problems.slice(0, 30)));
    process.exitCode = 1;
  }
  const missing = {},
    hits = {};
  let tried = 0;
  for (let i = 0; i < inputs.length; i += 30) {
    const batch = inputs.slice(i, i + 30).map(([tex, { keys, source, lines }]) => ({
      html: (lines ?? [tex])
        .map((line) =>
          renderToString(line, {
            trust: false,
            displayMode: !lines && !source.startsWith('sample-'),
            throwOnError: true,
            strict: 'error',
            maxSize: 15,
            maxExpand: 300,
          }),
        )
        .join(''),
      keys,
      source,
    }));
    const result = await page.evaluate(
      (rows) =>
        rows.map(({ html, keys }) => {
          const node = document.createElement('div');
          node.innerHTML = html;
          const markup = () =>
            Array.from(node.querySelectorAll('.katex-mathml'), (tree) => tree.innerHTML).join('');
          const before = markup();
          if (!before) throw Error('Missing accessible math');
          const matches = keys.map((key) => {
            window.checkSign(node, key);
            return !!node.querySelector('.katex-html .mr-mark');
          });
          window.checkSign(node);
          if (node.querySelector('.mr-mark') || markup() !== before)
            throw Error('Paint layer did not reset');
          return matches;
        }),
      batch,
    );
    for (let j = 0; j < result.length; j++) {
      const [tex, { keys, source }] = inputs[i + j];
      result[j].forEach((ok, m) => {
        const key = keys[m];
        tried++;
        if (ok) {
          hits[key] = (hits[key] ?? 0) + 1;
          return;
        }
        const item = (missing[key] ??= { count: 0, samples: [] });
        item.count++;
        if (item.samples.length < 3) item.samples.push({ source, tex: tex.slice(0, 180) });
      });
    }
  }
  console.log(
    JSON.stringify({
      counts,
      unique: rows.size,
      examples: examples.length,
      lessonPanels: lessons.length,
      tried,
      unmatched: Object.fromEntries(Object.entries(missing).map(([k, v]) => [k, v.count])),
    }),
  );
  if (Object.keys(missing).length) {
    console.error(JSON.stringify(missing, null, 2));
    process.exitCode = 1;
  }
  assert.deepEqual(Object.keys(hits).sort(), Object.keys(symbols).sort());
} finally {
  await browser.close();
}
