// Runs every article's Python in the same Python the browser uses and writes down which ones work:
//   node scripts/check-article-run.mjs [part/parts]   (parts can run at the same time, then --join)
//   node scripts/check-article-run.mjs --join [file]  (default: src/data/runnable.json)
//   node scripts/check-article-run.mjs --check <file> (fails if a listed article no longer runs)
// The result, src/data/runnable.json, gives the articles that get a Run button and how many seconds
// of processor time each program took. .github/workflows/programs.yml does all of this.
import { readFileSync, readdirSync, writeFileSync, existsSync, unlinkSync } from 'node:fs';
import { Worker } from 'node:worker_threads';
import { loadPyodide } from '../public/pyodide/pyodide.mjs';

const dir = 'src/content/articles/en/';
const program = (file) =>
  readFileSync(file, 'utf8').match(/^```python[^\n]*\n([\s\S]*?)^```/m)?.[1];
// Seconds of processor time, so that a busy computer does not fail a program. Slower than this and
// nobody would wait for it in a browser.
const LIMIT = Number(process.env.LIMIT ?? 120);
const partFile = (i) => `src/data/runnable.part-${i}.json`;
const listed = 'src/data/runnable.json';
if (process.argv[2] === '--check') {
  const [now, before] = [process.argv[3], listed].map((f) => JSON.parse(readFileSync(f, 'utf8')));
  const broken = Object.keys(before).filter((id) => !(id in now));
  const added = Object.keys(now).filter((id) => !(id in before));
  if (added.length) console.log(`Could also have a Run button: ${added.join(', ')}`);
  if (broken.length) {
    console.error(`No longer runs in the browser: ${broken.join(', ')}`);
    process.exit(1);
  }
  console.log(`All ${Object.keys(before).length} listed programs run.`);
} else if (process.argv[2] === '--join') {
  const all = {};
  for (let i = 0; existsSync(partFile(i)); i++) {
    Object.assign(all, JSON.parse(readFileSync(partFile(i), 'utf8')));
    unlinkSync(partFile(i));
  }
  const good = {};
  for (const id of Object.keys(all).sort())
    if (all[id].error) console.log(id, all[id].error);
    else good[id] = Math.round(all[id].ms / 1000);
  writeFileSync(process.argv[3] ?? listed, JSON.stringify(good) + '\n');
  const slow = Object.entries(good).filter(([, seconds]) => seconds > 8);
  console.log(
    `${Object.keys(good).length} of ${Object.keys(all).length} run; slow: ${slow.map(([id, n]) => `${id} ${n}s`).join(', ') || 'none'}`,
  );
} else {
  const [part, parts] = (process.argv[2] ?? '0/1').split('/').map(Number);
  const lines = [];
  const py = await loadPyodide({
    indexURL: new URL('../public/pyodide/', import.meta.url).pathname,
    stdout: (l) => lines.push(l),
    stderr: (l) => lines.push(l),
  });
  // Python raises an interruption twice: in the program, where it is caught below, and here.
  process.on('unhandledRejection', (e) => {
    if (e?.type !== 'KeyboardInterrupt') throw e;
  });
  // A second thread stops a program that runs too long.
  const stop = new Int32Array(new SharedArrayBuffer(4));
  py.setInterruptBuffer(new Uint8Array(stop.buffer));
  const clock = new Worker(
    `const { parentPort, workerData } = require('node:worker_threads');
     const used = () => { const { user, system } = process.cpuUsage(); return (user + system) / 1e6; };
     let end = Infinity; parentPort.on('message', (on) => { end = on ? used() + ${LIMIT} : Infinity; });
     setInterval(() => { if (used() > end) { end = Infinity; workerData[0] = 2; } }, 500);`,
    { eval: true, workerData: stop },
  );
  // Programs already tried in an earlier, interrupted run are not run again.
  const result = existsSync(partFile(part)) ? JSON.parse(readFileSync(partFile(part), 'utf8')) : {};
  const files = readdirSync(dir).filter((_, i) => i % parts === part);
  for (const file of files) {
    const id = file.replace('.mdx', '');
    const code = program(dir + file);
    if (!code || result[id]) continue;
    const translated = program(`src/content/articles/zh/${file}`);
    if (translated !== code) throw Error(`English and Chinese Python must match for ${id}`);
    // Even num_threads=1 starts a native thread in SentencePieceTrainer.
    // The Wasm runtime aborts the entire shard before Python can catch that error.
    if (id === 'sentencepiece' && code.includes('SentencePieceTrainer.train(')) {
      result[id] = { ms: 0, error: 'The SentencePiece trainer requires native threads' };
      writeFileSync(partFile(part), JSON.stringify(result));
      continue;
    }
    lines.length = 0;
    const scope = py.globals.get('dict')();
    // Use the same entry point as running the example as a Python script.
    scope.set('__name__', '__main__');
    const start = process.cpuUsage();
    let error = '';
    stop[0] = 0;
    clock.postMessage(true);
    try {
      await py.loadPackagesFromImports(code, { messageCallback: () => {} });
      await py.runPythonAsync(code, { globals: scope, filename: 'article.py' });
    } catch (e) {
      error = String(e.message).trimEnd().split('\n').at(-1).slice(0, 160);
    }
    clock.postMessage(false);
    if (error === 'KeyboardInterrupt') error = `longer than ${LIMIT} seconds`;
    scope.destroy();
    const { user, system } = process.cpuUsage(start);
    result[id] = { ms: Math.round((user + system) / 1000), error };
    writeFileSync(partFile(part), JSON.stringify(result));
  }
  await clock.terminate();
  console.log(part, 'done', Object.keys(result).length);
}
