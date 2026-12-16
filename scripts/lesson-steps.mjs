// Records every lesson cell step by step, so a reader can watch it before Python has loaded.
// Runs the same Python as the page. The files are made at build time and not committed.
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { codeKey } from '../src/lib/code-key.mjs';

const CELL = /<PythonCell\b[^`]*code=\{`((?:[^`\\]|\\.)*)`\}/g;
/** Every cell in the lessons, as the page receives it. */
export function lessonCells() {
  const cells = [];
  for (const locale of ['en', 'zh'])
    for (const file of readdirSync(`src/content/lessons/${locale}`)) {
      const text = readFileSync(`src/content/lessons/${locale}/${file}`, 'utf8');
      for (const [, raw] of text.matchAll(CELL))
        cells.push({
          name: `${locale}/${file}`,
          code: raw.replace(/\\(.)/gs, (_, c) => ({ n: '\n', t: '\t' })[c] ?? c).trim(),
        });
    }
  return cells;
}

/** Starts Python and returns a function that records a program. */
export async function recorder() {
  const { loadPyodide } = await import('pyodide');
  const py = await loadPyodide({ stderr: () => {} });
  const { numpy } = JSON.parse(readFileSync('public/pyodide/pyodide-lock.json', 'utf8')).packages;
  await py.loadPackage(pathToFileURL(`public/pyodide/${numpy.file_name}`).href, {
    messageCallback: () => {},
  });
  py.runPython(readFileSync('public/py-steps.py', 'utf8'));
  py.runPython('import json\ndef record(code):\n    return json.dumps(steps(code))');
  return (code) => py.globals.get('record')(code);
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const record = await recorder();
  rmSync('public/steps', { recursive: true, force: true });
  mkdirSync('public/steps', { recursive: true });
  let bytes = 0;
  const done = new Set();
  for (const { code } of lessonCells()) {
    const key = codeKey(code);
    if (done.has(key)) continue;
    let made;
    try {
      made = record(code);
      // A program that draws random numbers has no fixed record; the page runs it live.
      if (record(code) !== made) continue;
    } catch (e) {
      if (String(e).includes('SyntaxError') || String(e).includes('IndentationError')) continue;
      throw e;
    }
    done.add(key);
    bytes += made.length;
    writeFileSync(`public/steps/${key}.json`, made);
  }
  console.log(`${done.size} lesson programs recorded, ${Math.round(bytes / 1024)} KB`);
  process.exit(0);
}
