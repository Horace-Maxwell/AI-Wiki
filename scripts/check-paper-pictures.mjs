/** Check the exact React SVG and labels of every case, both locales, locally in Chromium.
 * Full controls and URL behavior are exercised separately by the browser tests. */
import { chromium } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { strict as assert } from 'node:assert';
import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { research } from '../src/data/research/index.ts';
import { illustrated, paperLens } from '../src/data/paper-visuals/index.ts';
import { studioFrame } from '../src/lib/paper-pictures/studios.ts';
import { paperExperiments } from '../src/data/paper-experiments.ts';
import { paperModeCount, paperFocusCount } from '../src/lib/paper-equations.ts';
import { makePlot } from '../src/lib/change-plot.ts';
import { PaperDrawing, Picture } from '../src/components/studio/PaperVisual.tsx';
import { drawPaper } from '../src/lib/paper-pictures/index.ts';
import { readNote } from '../src/lib/paper-picture.ts';
const selection = process.argv.slice(2);
const expected = research.filter((r) => r.model).map((r) => r.id);
if (!selection.length)
  assert.deepEqual(
    illustrated.slice().sort(),
    expected.slice().sort(),
    'Visuals must match all numerical papers',
  );
const guides = illustrated.filter(
  (id) => !selection.length || selection.some((s) => id.includes(s)),
);
const demos = paperExperiments.filter(
  (e) =>
    !selection.length ||
    selection.some((k) => e.paper.includes(k) || k === '--studio' || k === e.kind),
);
assert(guides.length + demos.length > 0);
const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
const errors = new Map();
let renders = 0,
  states = 0,
  labels = 0;
const round = (x) => Math.round(100 * x) / 100;
try {
  const page = await browser.newPage({
    serviceWorkers: 'block',
    viewport: { width: 480, height: 800 },
    reducedMotion: 'reduce',
  });
  await page.route('**/*', (r) => r.abort());
  const font = readFileSync(
    'node_modules/@fontsource-variable/plus-jakarta-sans/files/plus-jakarta-sans-latin-wght-normal.woff2',
  ).toString('base64');
  await page.setContent(
    `<style>@font-face{font-family:paper;src:url(data:font/woff2;base64,${font}) format('woff2');font-weight:100 900} *{box-sizing:border-box} :root{--display:paper,Arial,sans-serif} .trace-picture svg{display:block;width:320px;font-family:var(--display);font-variant-numeric:tabular-nums}p{display:none}</style><main></main>`,
  );
  await page.evaluate(async () => {
    await document.fonts.load('660 15px paper');
    await document.fonts.ready;
  });
  let batch = [];
  const measure = async () => {
    if (!batch.length) return;
    const result = await page.evaluate((rows) => {
      document.querySelector('main').innerHTML = rows.map((r) => r.html).join('');
      const issues = [];
      const svgs = [...document.querySelectorAll('svg')];
      let labels = 0;
      for (const [i, svg] of svgs.entries()) {
        const texts = [...svg.querySelectorAll('text')].map((n) => [n.textContent, n.getBBox()]);
        const problem = (...why) =>
          issues.push([rows[i].kind, rows[i].locale, rows[i].x, rows[i].step, ...why]);
        labels += texts.length;
        // Bound the central ink band, excluding leading. Catch rules across
        // decimals, dots covering digits and borders passing through words.
        // A lightly tinted box intentionally behind a label is fine.
        const segments = [],
          dots = [],
          fills = [];
        const attr = (el, name) => Number(el.getAttribute(name));
        for (const el of svg.querySelectorAll('rect,line,circle')) {
          if (el.localName === 'rect') {
            const x = attr(el, 'x'),
              y = attr(el, 'y'),
              w = attr(el, 'width'),
              h = attr(el, 'height');
            if (!w || !h) continue;
            if (attr(el, 'fill-opacity') === 1) fills.push([x, y, w, h]);
            if (el.getAttribute('stroke') !== 'none') {
              segments.push(
                [x, y, x + w, y],
                [x + w, y, x + w, y + h],
                [x + w, y + h, x, y + h],
                [x, y + h, x, y],
              );
            }
          } else if (el.localName === 'line') {
            segments.push(['x1', 'y1', 'x2', 'y2'].map((k) => attr(el, k)));
          } else
            dots.push([
              attr(el, 'cx'),
              attr(el, 'cy'),
              attr(el, 'r'),
              el.getAttribute('fill') === 'var(--raised)',
            ]);
        }
        for (const [s, r] of texts) {
          const left = r.x + 1,
            right = r.x + r.width - 1,
            top = r.y + 0.23 * r.height,
            bottom = r.y + 0.77 * r.height;
          const hits = ([x, y, u, v]) => {
            if (
              Math.max(x, u) <= left ||
              Math.min(x, u) >= right ||
              Math.min(y, v) >= bottom ||
              Math.max(y, v) <= top
            )
              return false;
            if (x === u || y === v) return true;
            const xa = (left - x) / (u - x),
              xb = (right - x) / (u - x),
              ya = (top - y) / (v - y),
              yb = (bottom - y) / (v - y);
            return (
              Math.max(0, Math.min(xa, xb), Math.min(ya, yb)) <
              Math.min(1, Math.max(xa, xb), Math.max(ya, yb))
            );
          };
          const segment = segments.find(hits);
          if (segment) problem('line', s, ...segment);
          const point = dots.find(([x, y, a, ring]) => {
            const near = Math.hypot(
              Math.max(0, left - x, x - right),
              Math.max(0, top - y, y - bottom),
            );
            const far = Math.hypot(
              Math.max(Math.abs(left - x), Math.abs(right - x)),
              Math.max(Math.abs(top - y), Math.abs(bottom - y)),
            );
            return near < a && (!ring || far > a);
          });
          if (point) problem('point', s, ...point);
          const fill = fills.find(
            ([x, y, w, h]) => x < right && x + w > left && y < bottom && y + h > top,
          );
          if (fill) problem('fill', s, ...fill);
        }
        for (const [j, [s, r]] of texts.entries()) {
          if (
            !r.width ||
            !r.height ||
            r.x < -0.5 ||
            r.y < -0.5 ||
            r.x + r.width > 320.5 ||
            r.y + r.height > 160.5
          )
            problem('outside', s, r.x, r.y, r.width);
          for (const [q, t] of texts.slice(j + 1)) {
            const w = Math.min(r.x + r.width, t.x + t.width) - Math.max(r.x, t.x);
            const h = Math.min(r.y + r.height, t.y + t.height) - Math.max(r.y, t.y);
            if (w > 1 && h > 2) problem('collision', s, q, w, h);
          }
        }
      }
      return { issues, labels, count: svgs.length };
    }, batch);
    assert.equal(result.count, batch.length);
    for (const issue of result.issues) {
      const key = issue[0] + ' ' + issue[1] + ' ' + issue[4];
      if (!errors.has(key))
        errors.set(
          key,
          issue.map((v) => (typeof v === 'number' ? round(v) : v)),
        );
    }
    labels += result.labels;
    renders += batch.length;
    batch = [];
  };
  for (const id of guides) {
    const t = research.find((r) => r.id === id)?.model;
    assert(t, id);
    states += t.rows.length;
    for (const locale of ['en', 'zh']) {
      const lens = paperLens(id, locale);
      assert(lens && new Set(lens.notes).size === 3, id);
      for (const row of t.rows) {
        for (let step = 0; step < 3; step++) {
          const note = readNote(lens.notes[step], row);
          assert(!/@|NaN|undefined|Infinity/.test(note), id + ' caption ' + note);
          const marks = drawPaper(lens.kind, locale, row, step);
          assert(
            marks.some((m) => m.kind === 'label'),
            id,
          );
          for (const m of marks) {
            assert(
              Object.values(m).every((v) => typeof v !== 'number' || Number.isFinite(v)),
              id + ' ' + JSON.stringify(m),
            );
            if (m.kind === 'box') assert(m.w >= 0 && m.h >= 0, id + ' ' + JSON.stringify(m));
            if (m.kind === 'label') assert(m.size >= 12, id + ' label size');
            if ('x' in m) {
              const right = m.x + (m.w ?? 0),
                bottom = m.y + (m.h ?? 0);
              assert(m.x >= 0 && m.y >= 0 && right <= 320 && bottom <= 160, id + ' shape bounds');
              if (m.kind === 'line')
                assert(m.u >= 0 && m.v >= 0 && m.u <= 320 && m.v <= 160, id + ' line endpoint');
            }
          }
          const html = renderToStaticMarkup(createElement(Picture, { lens, row, step, locale }));
          assert(!/NaN|Infinity|undefined/.test(html), id);
          batch.push({ kind: lens.kind, locale, step, x: row[0], html });
          if (batch.length >= 60) await measure();
        }
      }
    }
  }
  const baseRenders = renders + batch.length;
  let settings = 0;
  for (const e of demos) {
    const initial = makePlot(e, 0, 0);
    for (const { n, x } of initial.points) {
      for (let mode = 0; mode < paperModeCount(e.kind); mode++) {
        for (let focus = 0; focus < paperFocusCount(e.kind, n); focus++) {
          settings++;
          for (const locale of ['en', 'zh']) {
            for (let step = 0; step < 3; step++) {
              const frame = studioFrame(e.kind, x, locale, step, mode, focus);
              const marks = frame.marks;
              assert(
                frame.note.trim() && frame.labels.length === 3 && frame.values.length === 3,
                e.paper,
              );
              assert.equal(frame.values[2], initial.metric.read(n, mode, focus));
              for (const m of marks) {
                assert(
                  Object.values(m).every((v) => typeof v !== 'number' || Number.isFinite(v)),
                  e.paper,
                );
                if (m.kind === 'label') assert(m.size >= 12);
                if (m.kind === 'box') assert(m.w >= 0 && m.h >= 0);
                if ('x' in m)
                  assert(
                    m.x >= -1e-7 &&
                      m.y >= -1e-7 &&
                      m.x + (m.w ?? 0) <= 320.00001 &&
                      m.y + (m.h ?? 0) <= 160.00001,
                    e.paper + ' ' + JSON.stringify(m),
                  );
              }
              const html =
                '<div class="trace-picture">' +
                renderToStaticMarkup(createElement(PaperDrawing, { marks })) +
                '</div>';
              assert(!/NaN|Infinity|undefined/.test(html), e.paper);
              batch.push({ kind: e.kind, locale, step, x, html });
              if (batch.length >= 80) await measure();
            }
          }
        }
      }
    }
  }
  await measure();
  console.log(
    JSON.stringify({
      studios: demos.length,
      studioSettings: settings,
      studioRenders: renders - baseRenders,
    }),
  );
  console.log(
    JSON.stringify({ guides: guides.length, states, renders, labels, failures: errors.size }),
  );
  for (const item of errors.values()) console.log(JSON.stringify(item));
  if (errors.size) process.exitCode = 1;
} finally {
  await browser.close();
}
