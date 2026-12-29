/**
 * Optional end-to-end Pyodide check on the same checked programs used by
 * check-paper-python.mjs. Serve only the project runtime on ephemeral loopback.
 * Private reader data, online dependencies and saved programs aren't used.
 */
import { chromium } from '@playwright/test';
import { createServer } from 'node:http';
import { once } from 'node:events';
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
import { evidenceProgram } from '../src/lib/paper-portable.ts';

export async function checkInWorker(programs, reviews) {
  const files = new Map(
    [
      ['/py-worker.js', 'text/javascript'],
      ['/py-steps.py', 'text/plain'],
      ['/pyodide/pyodide.mjs', 'text/javascript'],
      ['/pyodide/pyodide.asm.mjs', 'text/javascript'],
      ['/pyodide/pyodide.asm.wasm', 'application/wasm'],
      ['/pyodide/pyodide-lock.json', 'application/json'],
      ['/pyodide/python_stdlib.zip', 'application/zip'],
    ].map(([name, mime]) => [name, { mime, bytes: readFileSync('public' + name) }]),
  );
  const missed = [];
  const server = createServer((req, res) => {
    if (req.url === '/')
      return res
        .writeHead(200, { 'Content-Type': 'text/html' })
        .end('<!doctype html><title>Paper calculations</title><link rel="icon" href="data:,">');
    const resource = files.get(req.url);
    if (!resource) {
      missed.push(req.url);
      return res.writeHead(404).end();
    }
    res.writeHead(200, { 'Content-Type': resource.mime }).end(resource.bytes);
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  const addr = server.address();
  assert.ok(addr && typeof addr !== 'string');
  const origin = 'http://127.0.0.1:' + addr.port;
  let browser;
  try {
    browser = await chromium.launch();
    const page = await browser.newPage();
    await page.route('**/*', (r) =>
      r
        .request()
        .url()
        .startsWith(origin + '/')
        ? r.continue()
        : r.abort(),
    );
    await page.goto(origin);
    const tables = reviews.flatMap((r) =>
      ['en', 'zh'].map((lang) => ({
        id: r.id,
        code: evidenceProgram(r, lang),
        scale: 10 ** r.comparison.precision,
        points: r.comparison.rows.map(([, v]) => v),
      })),
    );
    for (const entry of tables) {
      entry.code += '\nprint(*last_place)';
    }
    const stats = { calculations: 0, tables: 0, steps: 0 };
    // Recycle the worker at batch boundaries, like opening a new exercise.
    const tasks = [...tables, ...programs];
    for (let i = 0; i < tasks.length; i += 800) {
      const batch = tasks.slice(i, i + 800);
      const result = await page.evaluate(async (rows) => {
        const worker = new Worker('/py-worker.js', { type: 'module' });
        const response = () =>
          new Promise((resolve, reject) => {
            const timeout = setTimeout(() => reject(Error('Worker timed out')), 30000);
            worker.onmessage = (e) => {
              clearTimeout(timeout);
              resolve(e.data);
            };
            worker.onerror = (e) => {
              clearTimeout(timeout);
              reject(Error(e.message));
            };
          });
        let frames = 0,
          calculations = 0,
          tables = 0;
        try {
          if ((await response()).type !== 'ready') throw Error('Runtime failed to start');
          for (const row of rows) {
            const task = response();
            worker.postMessage({ code: row.code, steps: !row.points });
            const result = await task;
            const fail = (detail) => {
              throw Error(row.id + ' · ' + detail);
            };
            if (result.type !== 'done' || result.error) fail(result.error || 'no result');
            if (row.points) {
              const numbers = result.text.trim().split('\n').at(-1).split(/\s+/).map(Number);
              if (
                numbers.length !== row.points.length ||
                numbers.some((v, j) => v !== Math.round(row.points[j] * row.scale))
              )
                fail('table ' + numbers);
              tables++;
              continue;
            }
            const t = result.trace;
            if (!t?.steps?.length || t.more || t.error) fail(t?.error ?? 'incomplete trace');
            const lines = t.text.trim().split('\n');
            if (lines.length !== 3) fail('expected three lines');
            for (let j = 1; j <= 3; j++) {
              const [label, str] = lines[j - 1].split(' = ');
              const expected = row.row[j],
                actual = Number(str),
                key = row.names[j];
              if (
                label !== key ||
                !Number.isFinite(actual) ||
                Math.abs(actual - expected) > Math.max(1e-12, Math.abs(expected) * 1e-10)
              )
                fail(key + ' ' + actual + ' vs ' + expected);
              if (
                !t.steps.some(
                  (s) => s.kind === 'line' && s.frames.length === 1 && s.to?.includes(key),
                )
              )
                fail('missing assignment ' + key);
            }
            calculations++;
            frames += t.steps.length;
          }
          return { calculations, tables, steps: frames };
        } finally {
          worker.terminate();
        }
      }, batch);
      stats.calculations += result.calculations;
      stats.tables += result.tables;
      stats.steps += result.steps;
      console.log('Pyodide', i + batch.length, '/', tasks.length);
    }
    assert.equal(stats.tables, tables.length);
    assert.equal(stats.calculations, programs.length);
    assert.deepEqual(missed, []);
    console.log('Browser worker', JSON.stringify(stats));
  } finally {
    await browser?.close();
    server.close();
    server.closeAllConnections();
  }
}
