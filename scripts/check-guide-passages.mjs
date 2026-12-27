/** Verify the close-reading adapter against the final HTML of every article.
 * The detached parser never runs the page scripts. The browser cannot fetch
 * images or third-party materials. The e2e tests separately exercise live
 * equation wrappers, navigation and a no-equation history article. */
import { chromium } from '@playwright/test';
import { readFileSync, globSync } from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';
import katex from 'katex';
import assert from 'node:assert/strict';
import { join } from 'node:path';

const base = process.argv[2] || 'dist';
const paths = globSync(join(base, '{en,zh}', 'wiki', '*', 'index.html')).sort();
assert.equal(paths.length, 2000);
const code = stripTypeScriptTypes(readFileSync('src/lib/guide-passage.ts', 'utf8'));

const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
const page = await browser.newPage({ javaScriptEnabled: true, serviceWorkers: 'block' });
const text = new Set();
const issues = [];
const languages = new Map();
let sections = 0,
  equations = 0,
  links = 0;
try {
  await page.route('**/*', (route) => route.abort());
  await page.setContent('<main></main>');
  // Only this repository's static TypeScript module executes. Article
  // content is parsed in detached templates with an inert document.
  await page.addScriptTag({
    type: 'module',
    content: code + '\nwindow.pickReading = readPassage;',
  });
  await page.waitForFunction(() => typeof window.pickReading === 'function');
  for (let i = 0; i < paths.length; i += 12) {
    const batch = paths.slice(i, i + 12);
    const inputs = batch.map((file) => {
      const source = readFileSync(file, 'utf8');
      return ['theory', 'implementation', 'limitations']
        .map((id) => {
          const start = source.indexOf('<h2 id="' + id + '">');
          const end = source.indexOf('<h2', start + 10);
          assert.ok(start >= 0 && end > start, file);
          return source.slice(start, end);
        })
        .join('');
    });
    const result = await page.evaluate((inputs) => {
      const read = window.pickReading;
      const root = document.querySelector('main');
      return inputs.map((markup) => {
        const t = document.createElement('template');
        t.innerHTML = markup;
        // Work with a safe DOM snapshot. No script, editor or imported widget
        // participates in the detached calculation.
        t.content
          .querySelectorAll(
            'script,style,iframe,object,embed,img,source,video,audio,template,astro-island,svg,link,meta',
          )
          .forEach((el) => el.remove());
        t.content.querySelectorAll('*').forEach((el) => {
          for (const attr of [...el.attributes]) {
            if (!['id', 'class', 'href', 'encoding', 'hidden', 'aria-hidden'].includes(attr.name))
              el.removeAttribute(attr.name);
          }
        });
        const fragment = document.createElement('div');
        fragment.className = 'article-prose';
        fragment.append(t.content);
        root.replaceChildren(fragment);
        return ['theory', 'implementation', 'limitations'].map((id, index) => {
          const record = read(id);
          const entries = record?.content || [];
          const first = entries.findIndex((x) => x.kind === 'equation');
          const output = entries.slice(0, first >= 0 ? first + 2 : 2);
          const runs = output.flatMap((x) => x.runs || []);
          const tex = output.filter((x) => x.tex).map((x) => x.tex);
          const target = output.find((x) => x.kind === 'equation');
          const starts = ['theory', 'implementation', 'limitations'].map((k) =>
            fragment.querySelector('h2#' + k),
          );
          const expected = [...fragment.querySelectorAll('[id^="equation-"]')].find(
            (m) =>
              starts[index].compareDocumentPosition(m) & Node.DOCUMENT_POSITION_FOLLOWING &&
              (!starts[index + 1] ||
                m.compareDocumentPosition(starts[index + 1]) & Node.DOCUMENT_POSITION_FOLLOWING),
          );
          const complete =
            !!record?.heading &&
            output.length > 0 &&
            (!expected ||
              (target?.href === '#' + expected.id &&
                target?.tex === expected.querySelector('annotation')?.textContent));
          return {
            id,
            complete,
            displays: tex.length,
            tex: [...tex, ...runs.filter((a) => a.kind === 'math').map((a) => a.text)],
            links: runs.filter((a) => a.kind === 'link').length,
          };
        });
      });
    }, inputs);
    for (const [index, blocks] of result.entries()) {
      const file = batch[index];
      const topic = file.split('/').at(-2);
      const trace = blocks.map((b) => b.displays);
      if (languages.has(topic)) {
        if (JSON.stringify(languages.get(topic)) !== JSON.stringify(trace))
          issues.push({ file, trace, other: languages.get(topic) });
        languages.delete(topic);
      } else languages.set(topic, trace);
      for (const block of blocks) {
        if (!block.complete)
          issues.push({
            file,
            section: block.id,
            reason: 'incomplete passage or dropped equation',
          });
        sections++;
        equations += block.displays;
        links += block.links;
        for (const source of block.tex) {
          if (text.has(source)) continue;
          try {
            katex.renderToString(source, {
              throwOnError: true,
              output: 'htmlAndMathml',
              strict: 'error',
              trust: false,
              maxExpand: 300,
              maxSize: 15,
            });
          } catch (err) {
            issues.push({ file, section: block.id, reason: err.message.slice(0, 145) });
          }
          text.add(source);
        }
      }
    }
  }
  assert.equal(languages.size, 0);
  console.log(
    JSON.stringify({
      articles: paths.length,
      sections,
      equations,
      uniqueTex: text.size,
      links,
      issues: issues.length,
    }),
  );
  if (issues.length) {
    console.error(JSON.stringify(issues.slice(0, 12)));
    process.exitCode = 1;
  }
} finally {
  await browser.close();
}
