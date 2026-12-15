// Serve Python from our own site, so lessons do not depend on an outside CDN.
import { cpSync, mkdirSync } from 'node:fs';
const files = [
  'pyodide.mjs',
  'pyodide.asm.mjs',
  'pyodide.asm.wasm',
  'python_stdlib.zip',
  'pyodide-lock.json',
];
mkdirSync('public/pyodide', { recursive: true });
for (const file of files) cpSync(`node_modules/pyodide/${file}`, `public/pyodide/${file}`);
