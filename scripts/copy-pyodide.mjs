// Serve Python and NumPy from our own site, so lessons do not depend on an outside CDN.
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

// The npm package leaves NumPy out; fetch the exact file its lock names and check the hash.
const { version } = JSON.parse(readFileSync(`${from}/package.json`, 'utf8'));
const lock = JSON.parse(readFileSync(`${from}/pyodide-lock.json`, 'utf8'));
const { file_name: name, sha256 } = lock.packages.numpy;
const matches = (data) => createHash('sha256').update(data).digest('hex') === sha256;
const target = `${to}/${name}`;
if (!existsSync(target) || !matches(readFileSync(target))) {
  const response = await fetch(`https://cdn.jsdelivr.net/pyodide/v${version}/full/${name}`);
  if (!response.ok) throw new Error(`NumPy download failed: ${response.status}`);
  const data = Buffer.from(await response.arrayBuffer());
  if (!matches(data)) throw new Error('NumPy download does not match pyodide-lock.json');
  writeFileSync(target, data);
}
