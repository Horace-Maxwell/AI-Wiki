// Inspect the actual quizzes and use Chrome font measurements on every computed frame.
import { chromium } from '@playwright/test';
import { renderToStaticMarkup } from 'react-dom/server';
import { createElement } from 'react';
import { lessonOrder } from '../src/data/lessons.ts';
import { workFor } from '../src/lib/recall.ts';
import Formula from '../src/components/lesson/Formula.tsx';
import RecallGraph from '../src/components/lesson/RecallGraph.tsx';
const port = Number(process.env.AI_WIKI_READER_PORT ?? 4323);
if (!Number.isInteger(port) || port < 1024 || port > 65535) throw Error('Invalid preview port');
const base = 'http://127.0.0.1:' + port;
const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
const errors = [],
  seen = new Set();
function flag(key, ...details) {
  const note = key + ' ' + details.join(' ');
  const kind = note.replace(/ @ -?[.\d]+/g, '');
  if (!seen.has(kind) && seen.size < 60) console.log(note);
  errors.push(note);
  seen.add(kind);
}
const parts = [
  ...lessonOrder.map(({ lesson }) => 'learn/' + lesson.id),
  'explainers/kv-cache',
  'explainers/train-gpt',
];
let pages = 0,
  drawings = 0,
  typeset = 0,
  labels = 0,
  widths = 0;
async function run(locale) {
  const page = await browser.newPage({
    reducedMotion: 'reduce',
    colorScheme: locale === 'zh' ? 'dark' : 'light',
  });
  page.setDefaultTimeout(20000);
  page.on('pageerror', (e) => flag(page.url(), e.message.slice(0, 160)));
  page.on('console', (m) => {
    if (['error', 'warning'].includes(m.type())) flag(page.url(), m.text().slice(0, 160));
  });
  const qs = await (await page.request.get(base + '/practice/' + locale + '.json')).json();
  const bank = new Map(qs.map((q) => [q.key, q]));
  if (bank.size !== 90) throw Error('Expected 90 lesson questions');
  const scenes = [],
    expressions = [];
  for (const part of parts) {
    const id = part.split('/')[1],
      url = base + '/' + locale + '/' + part + '/';
    const isLesson = part.startsWith('learn/');
    if (process.argv.includes('--frames') && part !== parts[0]) break;
    try {
      const result = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 40000 });
      if (!result?.ok()) throw Error('URL ' + result?.status());
      for (const key of [id + '-1', id + '-2']) {
        const w = page.locator('#check-' + key);
        await w.scrollIntoViewIfNeeded();
        await w.locator('xpath=ancestor::astro-island[1][@ssr]').waitFor({ state: 'detached' });
        const lesson = bank.get(key);
        if (isLesson) {
          const contents = await w.evaluate((e) => {
            const source = (el) => {
              const copy = el.cloneNode(true);
              for (const box of copy.querySelectorAll('.quiz-inline')) {
                if (!box.querySelector('math annotation')?.textContent)
                  throw Error('inline math did not render');
                box.replaceWith(box.dataset.original);
              }
              return copy.textContent;
            };
            const prompt = e.querySelector('h3'),
              opts = [...e.querySelectorAll('.wc-answers button')];
            const labels = [prompt, ...opts].map((e) => e.getAttribute('aria-label'));
            const visual = [source(prompt), ...opts.map((btn) => source(btn.children[1]))];
            if (JSON.stringify(labels) !== JSON.stringify(visual))
              throw Error('question and accessible name differ');
            return visual;
          });
          const reference = [lesson.question, ...lesson.options.map((o) => o.text)];
          if (JSON.stringify(contents) !== JSON.stringify(reference))
            flag(key, 'different inline and practice text', contents[0]);
          await w
            .locator('.wc-answers button')
            .nth(lesson.options.findIndex((o) => o.right))
            .click();
        } else {
          for (let i = 0; i < 3 && !(await w.locator('.is-right').count()); i++)
            await w.locator('.wc-answers button').nth(i).click();
        }
        const part = w.locator('.wc-math'),
          state = workFor(key, locale);
        if (state.tex) {
          const expected = [state.tex.rule, state.tex.value];
          const rendered = await part.locator('.katex-mathml math annotation').allTextContents();
          if (JSON.stringify(rendered) !== JSON.stringify(expected))
            flag(key, 'unexpected math', rendered);
          await part.locator('.worked-head button').click();
          const copied = await part.locator('.worked-source code').textContent();
          if (copied !== expected.map((t) => String.raw`\[${t}\]`).join('\n'))
            flag(key, 'source', copied);
          const announced = await w.locator('.wc-detail .sr-only').textContent();
          if (announced !== state.proof) flag(key, 'announcement', announced);
        } else {
          const text = await part.textContent();
          if (text !== state.proof) flag(key, 'unexpected code', text);
        }
      }
      await page.evaluate(() => document.fonts.ready);
      for (const width of [320, 390, 880, 1160, 1460]) {
        await page.setViewportSize({ width, height: 936 });
        const messages = await page.evaluate(async () => {
          await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
          const errs = [];
          const q = (s) => [...document.querySelectorAll(s)];
          if (document.documentElement.scrollWidth > innerWidth + 1) errs.push('document');
          for (const el of q(
            '.worked-check,.worked-check :is(h3,h4,button,.wc-explain,.wc-frame,.wc-actions,.wc-detail,label,.wc-playback,.wc-equation,.worked-lines,.worked-lines>.live-tex,.worked-source code),.recall-link,.recall-link a',
          )) {
            const b = el.getBoundingClientRect();
            if (b.width < 1) continue;
            if (b.x < -0.5 || b.right > innerWidth + 1 || el.scrollWidth - el.clientWidth > 2)
              errs.push([el.tagName, el.className, el.scrollWidth - el.clientWidth].join(':'));
          }
          const defs = q('.review-plot defs [id]').map((e) => e.id);
          if (new Set(defs).size !== defs.length) errs.push('duplicate SVG IDs');
          return errs;
        });
        if (messages.length) flag(url, width, ...messages);
        widths++;
      }
      pages++;
    } catch (e) {
      flag(url, String(e).slice(0, 200));
    }
  }
  for (const part of parts)
    for (const n of [1, 2]) {
      const k = part.split('/')[1] + '-' + n;
      const w = workFor(k, locale);
      scenes.push([k, false, w.picture]);
      for (let i = 0; i <= Math.round((w.max - w.min) / w.step); i++) {
        const x = Number((w.min + w.step * i).toFixed(8));
        const result = workFor(k, locale, x);
        scenes.push([k + ' @ ' + x, true, result.picture]);
        if (result.tex) expressions.push({ key: k + ' @ ' + x, expr: result.tex });
      }
    }
  await page.goto(base + '/' + locale + '/learn/practice/');
  await page.locator('.review-picker').waitFor();
  for (let start = 0; start < scenes.length; start += 50) {
    const frames = scenes.slice(start, start + 50).map(([key, reveal, picture], i) => [
      key,
      renderToStaticMarkup(createElement(RecallGraph, { picture, zh: locale === 'zh', reveal }), {
        identifierPrefix: 'inspect' + i,
      }),
    ]);
    const stats = await page.evaluate(async (rows) => {
      let mount = document.getElementById('review-inspector');
      if (!mount) {
        mount = document.createElement('div');
        mount.id = 'review-inspector';
        mount.className = 'worked-check';
        mount.style = 'display:block;width:520px';
        document.body.appendChild(mount);
      }
      mount.innerHTML = rows.map((r) => r[1]).join('');
      await document.fonts.ready;
      const results = [];
      let texts = 0;
      [...mount.querySelectorAll('svg')].forEach((svg, i) => {
        const id = rows[i][0],
          items = [...svg.querySelectorAll('text')];
        const labels = items.map((el) => ({ box: el.getBBox(), s: el.textContent }));
        texts += labels.length;
        labels.forEach(({ box: b, s }, j) => {
          if (b.x < -0.01 || b.y < -1 || b.x + b.width > 480.01 || b.y + b.height > 231)
            results.push([
              id,
              s,
              'clipped',
              Math.round(b.x),
              Math.round(b.y),
              Math.round(b.width),
              Math.round(b.height),
            ]);
          for (const { box: r, s: v } of labels.slice(0, j)) {
            const dx = Math.min(b.x + b.width, r.x + r.width) - Math.max(b.x, r.x);
            const dy = Math.min(b.y + b.height, r.y + r.height) - Math.max(b.y, r.y);
            if (dx > 1.5 && dy > 2)
              results.push([id, s, 'overlap', v, Math.round(dx), Math.round(dy)]);
          }
        });
      });
      return { results, texts };
    }, frames);
    drawings += frames.length;
    labels += stats.texts;
    for (const message of stats.results) flag(locale, ...message);
  }
  await page.setViewportSize({ width: 320, height: 890 });
  for (let start = 0; start < expressions.length; start += 45) {
    const rows = expressions
      .slice(start, start + 45)
      .map(({ key, expr }) => [
        key,
        [expr.rule, expr.value]
          .map((tex) => renderToStaticMarkup(createElement(Formula, { tex })))
          .join(''),
      ]);
    const over = await page.evaluate(async (rows) => {
      const mount = document.getElementById('review-inspector');
      // A conservative 224 px of formula content on a phone. Real chapter
      // frames, labels and source buttons are checked on the pages above.
      mount.style = 'display:block;width:224px';
      mount.innerHTML = rows
        .map(
          ([, html]) =>
            '<div class="wc-equation"><div class="worked-math" data-compact="true"><div class="worked-lines">' +
            html +
            '</div></div></div>',
        )
        .join('');
      await document.fonts.ready;
      const failures = [];
      for (const [i, el] of [...mount.children].entries()) {
        for (const line of el.querySelectorAll('.live-tex'))
          if (line.scrollWidth > line.clientWidth + 2)
            failures.push([
              rows[i][0],
              line.scrollWidth - line.clientWidth,
              line.querySelector('annotation').textContent.slice(0, 94),
            ]);
      }
      return failures;
    }, rows);
    typeset += rows.length;
    for (const row of over) flag(locale, ...row);
  }
  await page.close();
}
try {
  await Promise.all(['en', 'zh'].map(run));
  console.log({ pages, widths, drawings, labels, typeset, failures: errors.length });
  if (errors.length) process.exitCode = 1;
} finally {
  await browser.close();
}
