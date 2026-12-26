// Exercise the browser's actual Web Worker and compiled listings against a
// local static preview. Never evaluate code downloaded from the public site.
import { chromium } from '@playwright/test';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';

const port = Number(process.env.AI_WIKI_READER_PORT ?? 4323);
if (!Number.isInteger(port) || port < 1024 || port > 65535) throw Error('Invalid preview port');
const base = 'http://127.0.0.1:' + port;
const manifest = JSON.parse(readFileSync('src/data/runnable.json', 'utf8'));
const topics = Object.keys(manifest).sort();
const lock = JSON.parse(readFileSync('node_modules/pyodide/pyodide-lock.json', 'utf8'));
const allowed = new Set(['numpy', 'pandas']);
for (const name of allowed) for (const sub of lock.packages[name].depends) allowed.add(sub);
const wheels = new Set([...allowed].map((id) => '/pyodide/' + lock.packages[id].file_name));
const browser = await chromium.launch({ channel: process.env.CI ? undefined : 'chrome' });
const failed = [];
let executed = 0;
try {
  const context = await browser.newContext({ serviceWorkers: 'block' });
  await context.route('**/*', async (route) => {
    const u = new URL(route.request().url());
    if (u.origin === base && (!u.pathname.endsWith('.whl') || wheels.has(u.pathname))) {
      return route.continue();
    }
    failed.push('Unexpected dependency ' + u.pathname);
    return route.abort();
  });
  context.on('response', (r) => {
    if (r.status() >= 400) failed.push(r.status() + ' ' + new URL(r.url()).pathname);
  });
  const page = await context.newPage();
  page.on('pageerror', (e) => failed.push(e.message.slice(0, 160)));
  const res = await page.goto(base + '/py-worker.js');
  assert(res?.ok());
  assert.equal(
    await res.text(),
    readFileSync('public/py-worker.js', 'utf8'),
    'Worker differs from checkout',
  );
  // Every batch gets a new interpreter. Each program gets the same isolated
  // globals and stdout handling as the Run button. Both languages must carry
  // the identical executable listing, even after highlighting and escaping.
  for (let start = 0; start < topics.length; start += 32) {
    const group = topics.slice(start, start + 32).map((id) => {
      const read = (lang) => {
        const source = readFileSync(`src/content/articles/${lang}/${id}.mdx`, 'utf8');
        const blocks = [...source.matchAll(/^```python[^\n]*\n([\s\S]*?)^```/gm)];
        assert.equal(blocks.length, 1, id);
        return blocks[0][1].trimEnd();
      };
      const code = read('en');
      assert.equal(code, read('zh'), id);
      return { id, code };
    });
    const results = await page.evaluate(async (group) => {
      const worker = new Worker('/py-worker.js', { type: 'module' });
      const observations = [];
      const readListing = async (lang, id) => {
        const response = await fetch(`/${lang}/wiki/${id}/`);
        if (!response.ok) throw Error('Missing article ' + response.status);
        const html = await response.text();
        // A template parses inert markup. Embedded content and page scripts
        // must not trigger background downloads during this pass.
        const template = document.createElement('template');
        template.innerHTML = html;
        const listings = template.content.querySelectorAll(
          '.article-prose[data-run] pre[data-language="python"] code',
        );
        if (listings.length !== 1) throw Error('Expected one runnable ' + lang + ' block');
        return listings[0].textContent.trimEnd();
      };
      try {
        for (const { id, code } of group) {
          try {
            for (const lang of ['en', 'zh']) {
              if ((await readListing(lang, id)) !== code)
                throw Error('Published code mismatch in ' + lang);
            }
            const outcome = await new Promise((resolve, reject) => {
              const timeout = setTimeout(() => reject(Error('Worker timed out')), 240000);
              worker.onerror = (ev) => {
                clearTimeout(timeout);
                reject(Error(ev.message || 'Worker crashed'));
              };
              worker.onmessage = ({ data }) => {
                if (data.type === 'ready') return;
                clearTimeout(timeout);
                if (data.type === 'done') resolve(data);
                else reject(Error('Worker failed to start'));
              };
              worker.postMessage({ code, values: true });
            });
            observations.push({ id, error: outcome.error?.slice(-240) || '', ran: true });
          } catch (e) {
            observations.push({ id, error: e.message, ran: false });
            if (/Worker/.test(e.message)) break;
          }
        }
      } finally {
        worker.terminate();
      }
      return observations;
    }, group);
    for (const result of results) {
      if (result.ran) executed++;
      if (result.error) {
        failed.push(result.id);
        console.error(result.id, result.error);
      }
    }
    console.log(executed, 'of', topics.length, 'executed,', failed.length, 'issues');
    if (executed === 0 || results.length !== group.length) break;
  }
  assert.equal(executed, topics.length);
  assert.deepEqual(failed, []);
} finally {
  await browser.close();
}
