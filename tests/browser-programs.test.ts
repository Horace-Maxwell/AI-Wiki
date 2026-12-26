import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import runnable from '../src/data/runnable.json';
import { desktopExamples } from '../src/lib/desktop-examples';
import { GET, getStaticPaths } from '../src/pages/examples/desktop/[id].py';

describe('deliver every article script once', () => {
  it('covers all Python articles with either Run or a matched original file', () => {
    const list = (lang: string) =>
      readdirSync('src/content/articles/' + lang)
        .filter(
          (name) =>
            name.endsWith('.mdx') &&
            /^```python\b/m.test(readFileSync('src/content/articles/' + lang + '/' + name, 'utf8')),
        )
        .map((name) => name.slice(0, -4))
        .sort();
    const served = [...Object.keys(runnable), ...Object.keys(desktopExamples)].sort();
    expect(new Set(served).size).toEqual(served.length);
    for (const lang of ['en', 'zh']) expect(served).toEqual(list(lang));
  });
  it('exports only the six configured desktop listings with matching bytes in both languages', async () => {
    const paths = getStaticPaths();
    expect(paths).toHaveLength(6);
    for (const entry of paths) {
      const { id } = entry.params;
      const res = GET(entry);
      expect(res.status).toBe(200);
      expect(res.headers.get('Content-Disposition')).toContain(id + '.py');
      const body = await res.text();
      for (const locale of ['en', 'zh']) {
        const article = readFileSync(`src/content/articles/${locale}/${id}.mdx`, 'utf8');
        expect(article).toContain('```python\n' + body + '```');
      }
    }
    expect(GET({ params: { id: 'dataframes' } }).status).toBe(404);
  });
  it('has all five locked Python wheels even on a fresh build', () => {
    const lock = JSON.parse(readFileSync('node_modules/pyodide/pyodide-lock.json', 'utf8'));
    const ids = new Set(['pandas', 'numpy']);
    for (const id of ids) {
      const p = lock.packages[id];
      p.depends.forEach((dep: string) => ids.add(dep));
      const bytes = readFileSync('public/pyodide/' + p.file_name);
      expect(createHash('sha256').update(bytes).digest('hex')).toBe(p.sha256);
    }
    expect([...ids].sort()).toEqual(['numpy', 'pandas', 'python-dateutil', 'pytz', 'six']);
  });
});
