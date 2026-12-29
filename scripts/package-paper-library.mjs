/** Rebuild from an existing site or use --fresh with PAPER_DIST set to
 * a separate directory. Always keep the live preview and CI build intact. */
import { mkdirSync, writeFileSync, readFileSync } from 'node:fs';
import { dirname } from 'node:path';
import { buildPaperPack } from '../src/lib/paper-pack/index.ts';
const path = process.argv[2] ?? '.cache/qa-papers/ai-wiki-papers-offline.zip';
if (!path.endsWith('.zip')) throw Error('Expected an output .zip path');
const fresh = process.argv.includes('--fresh');
const dist = process.env.PAPER_DIST || 'dist';
if (fresh && (!process.env.PAPER_DIST || dist === 'dist'))
  throw Error('Use an isolated PAPER_DIST for a fresh run');
const bytes = await buildPaperPack(async (p, lang) => {
  const target = dist + '/' + lang + '/examples/papers/' + p.id + '.ipynb';
  if (!fresh) return JSON.parse(readFileSync(target, 'utf8'));
  const { paperNotebook } = await import('../src/lib/paper-notebook.ts');
  const book = await paperNotebook(p, lang);
  mkdirSync(dirname(target), { recursive: true });
  writeFileSync(target, JSON.stringify(book, null, 1) + '\n');
  return book;
});
mkdirSync(dirname(path), { recursive: true });
writeFileSync(path, bytes);
console.log(bytes.byteLength + ' bytes · ' + path);
