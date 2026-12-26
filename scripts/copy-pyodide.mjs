// Serve the browser interpreter and the wheels used by the published examples locally.
import { createHash } from 'node:crypto';
import { cpSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
const from = 'node_modules/pyodide';
const to = 'public/pyodide';
mkdirSync(to, { recursive: true });
for (const file of [
  'pyodide.mjs',
  'pyodide.asm.mjs',
  'pyodide.asm.wasm',
  'python_stdlib.zip',
  'pyodide-lock.json',
])
  cpSync(`${from}/${file}`, `${to}/${file}`);

// Node can fetch missing wheels while executing examples. A clean browser can only
// request our static files. Resolve the same transitive dependencies at build time.
const { version } = JSON.parse(readFileSync(`${from}/package.json`, 'utf8'));
const { packages } = JSON.parse(readFileSync(`${from}/pyodide-lock.json`, 'utf8'));
const needed = new Set(['numpy', 'pandas']);
for (const id of needed) {
  const pkg = packages[id];
  if (!pkg?.file_name?.endsWith('.whl') || !pkg.sha256) {
    throw new Error(`Missing locked Pyodide wheel for ${id}`);
  }
  for (const dependency of pkg.depends) needed.add(dependency);
}

for (const id of needed) {
  const { file_name: name, sha256 } = packages[id];
  const matches = (data) => createHash('sha256').update(data).digest('hex') === sha256;
  const target = `${to}/${name}`;
  if (existsSync(target) && matches(readFileSync(target))) continue;
  const response = await fetch(`https://cdn.jsdelivr.net/pyodide/v${version}/full/${name}`, {
    signal: AbortSignal.timeout(60000),
  });
  if (!response.ok) throw new Error(`${id} download failed: ${response.status}`);
  const data = Buffer.from(await response.arrayBuffer());
  if (!matches(data)) throw new Error(`${name} does not match pyodide-lock.json`);
  writeFileSync(target, data);
}
console.log(`Checked ${needed.size} Pyodide wheels for browser examples.`);
